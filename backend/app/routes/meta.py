
import secrets
from datetime import date, datetime, timedelta
from urllib.parse import urlencode

import requests
from fastapi import APIRouter, Body, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.config import META_APP_ID, META_APP_SECRET, META_REDIRECT_URI
from app.database import get_db
from app.models.user import User
from app.models.campaign import Campaign
from app.models.meta_connection import MetaConnection


router = APIRouter(prefix="/meta", tags=["Meta Integration"])

GRAPH_VERSION = "v23.0"
GRAPH_URL = f"https://graph.facebook.com/{GRAPH_VERSION}"
oauth_states = {}


# ---------------------------------------------------------
# Configuration and shared helpers
# ---------------------------------------------------------

def check_config():
    if not all([META_APP_ID, META_APP_SECRET, META_REDIRECT_URI]):
        raise HTTPException(
            status_code=500,
            detail="Meta OAuth configuration is incomplete.",
        )


def meta_request(method, path, token, params=None, data=None):
    try:
        response = requests.request(
            method,
            f"{GRAPH_URL}/{path.lstrip('/')}",
            params={**(params or {}), "access_token": token},
            data=data,
            timeout=30,
        )
        result = response.json()

    except (requests.RequestException, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Could not communicate with Meta.",
        )

    if not response.ok or "error" in result:
        error = result.get("error", {})
        raise HTTPException(
            status_code=502,
            detail=error.get("message", "Meta API request failed."),
        )

    return result


def get_connection(connection_key, db):
    if not connection_key:
        raise HTTPException(
            status_code=401,
            detail="Meta connection key is required.",
        )

    connection = (
        db.query(MetaConnection)
        .filter(MetaConnection.connection_key == connection_key)
        .first()
    )

    if not connection:
        raise HTTPException(
            status_code=401,
            detail="Meta connection not found. Please connect again.",
        )

    return connection


def normalize_account_id(account_id):
    if not account_id:
        raise HTTPException(
            status_code=400,
            detail="Ad account ID is required.",
        )

    account_id = str(account_id).strip()

    if account_id.startswith("act_"):
        return account_id

    return f"act_{account_id}"


def get_campaign_platform(meta_campaign_id, access_token):
    """
    Determine the platform using the campaign's ad-set targeting.

    Unknown is returned when Meta does not expose placement settings.
    The function does not guess from campaign names or objectives.
    """
    try:
        result = meta_request(
            "GET",
            f"{meta_campaign_id}/adsets",
            access_token,
            {
                "fields": "id,targeting",
                "limit": 100,
            },
        )
    except HTTPException:
        return "Unknown"

    platforms = set()
    placement_data_found = False

    for adset in result.get("data", []):
        targeting = adset.get("targeting") or {}
        placements = targeting.get("publisher_platforms")

        if placements:
            placement_data_found = True

            for platform in placements:
                if platform:
                    platforms.add(str(platform).strip().lower())

    if not placement_data_found or not platforms:
        return "Unknown"

    recognized = {"facebook", "instagram"}

    if platforms == {"facebook"}:
        return "Facebook"

    if platforms == {"instagram"}:
        return "Instagram"

    if platforms.issubset(recognized):
        return "Facebook + Instagram"

    return "Multiple/Other"


def get_meta_campaign(meta_campaign_id, access_token, account_id):
    """
    Retrieve a campaign and verify that it belongs to the selected
    ad account before allowing it to be imported or modified locally.
    """
    item = meta_request(
        "GET",
        meta_campaign_id,
        access_token,
        {
            "fields": (
                "id,account_id,name,objective,status,effective_status,"
                "start_time,stop_time"
            )
        },
    )

    expected_account_id = normalize_account_id(account_id).replace("act_", "")
    actual_account_id = str(item.get("account_id", "")).replace("act_", "")

    if not actual_account_id or actual_account_id != expected_account_id:
        raise HTTPException(
            status_code=403,
            detail="This campaign does not belong to the selected ad account.",
        )

    return item


def parse_campaign_dates(item):
    try:
        start_date = (
            date.fromisoformat(item["start_time"][:10])
            if item.get("start_time")
            else date.today()
        )
        end_date = (
            date.fromisoformat(item["stop_time"][:10])
            if item.get("stop_time")
            else start_date
        )
    except (ValueError, TypeError):
        start_date = date.today()
        end_date = start_date

    if end_date < start_date:
        end_date = start_date

    return start_date, end_date


# ---------------------------------------------------------
# Meta OAuth
# ---------------------------------------------------------

@router.get("/connect")
def connect_meta(
    user_id: int = Query(...),
    db: Session = Depends(get_db),
):
    check_config()

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    state = secrets.token_urlsafe(32)
    oauth_states[state] = user_id

    params = {
        "client_id": META_APP_ID,
        "redirect_uri": META_REDIRECT_URI,
        "state": state,
        "response_type": "code",
        "scope": (
            "ads_read,ads_management,"
            "pages_manage_posts,pages_read_engagement"
        ),
    }

    return RedirectResponse(
        f"https://www.facebook.com/{GRAPH_VERSION}/dialog/oauth?"
        + urlencode(params)
    )


@router.get("/callback", response_class=HTMLResponse)
def meta_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
    db: Session = Depends(get_db),
):
    check_config()

    if error:
        return HTMLResponse(
            "<h2>Meta authorization failed</h2><p>"
            + (error_description or error)
            + "</p>",
            status_code=400,
        )

    if not code or not state or state not in oauth_states:
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state. Please connect again.",
        )

    user_id = oauth_states.pop(state)

    try:
        response = requests.get(
            f"{GRAPH_URL}/oauth/access_token",
            params={
                "client_id": META_APP_ID,
                "client_secret": META_APP_SECRET,
                "redirect_uri": META_REDIRECT_URI,
                "code": code,
            },
            timeout=30,
        )
        result = response.json()

    except (requests.RequestException, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Could not exchange the authorization code.",
        )

    if not response.ok or not result.get("access_token"):
        raise HTTPException(
            status_code=502,
            detail=result.get("error", {}).get(
                "message",
                "Meta did not return an access token.",
            ),
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    connection = (
        db.query(MetaConnection)
        .filter(MetaConnection.user_id == user_id)
        .first()
    )

    if not connection:
        connection = MetaConnection(
            user_id=user_id,
            connection_key=secrets.token_urlsafe(32),
            access_token=result["access_token"],
        )
        db.add(connection)
    else:
        connection.connection_key = secrets.token_urlsafe(32)
        connection.access_token = result["access_token"]

    expires_in = result.get("expires_in")

    connection.token_expires_at = (
        datetime.utcnow() + timedelta(seconds=int(expires_in))
        if expires_in
        else None
    )

    try:
        db.commit()
        db.refresh(connection)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the Meta connection.",
        )

    return HTMLResponse(
        f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Meta Connected</title>
</head>
<body>
<h2>Meta account connected</h2>
<script>
if (window.opener && !window.opener.closed) {{
    window.opener.postMessage({{
        type: "META_CONNECTED",
        connectionKey: "{connection.connection_key}"
    }}, "*");
    window.close();
}}
</script>
</body>
</html>"""
    )


# ---------------------------------------------------------
# Connection status and disconnect
# ---------------------------------------------------------

@router.get("/connection")
def get_connection_status(
    user_id: int,
    db: Session = Depends(get_db),
):
    connection = (
        db.query(MetaConnection)
        .filter(MetaConnection.user_id == user_id)
        .first()
    )

    return {
        "connected": connection is not None,
        "connection_key": connection.connection_key if connection else None,
    }


@router.delete("/disconnect")
def disconnect_meta(
    user_id: int,
    db: Session = Depends(get_db),
):
    connection = (
        db.query(MetaConnection)
        .filter(MetaConnection.user_id == user_id)
        .first()
    )

    if connection:
        try:
            db.delete(connection)
            db.commit()
        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Could not disconnect the Meta account.",
            )

    return {
        "status": "success",
        "message": "Meta account disconnected.",
    }


# ---------------------------------------------------------
# Facebook Pages
# ---------------------------------------------------------

@router.get("/pages")
def get_facebook_pages(
    connection_key: str,
    db: Session = Depends(get_db),
):
    connection = get_connection(connection_key, db)

    result = meta_request(
        "GET",
        "me/accounts",
        connection.access_token,
        {"fields": "id,name,access_token,tasks", "limit": 100},
    )

    # Never expose Page access tokens to the frontend.
    return {
        "status": "success",
        "pages": [
            {
                "id": page["id"],
                "name": page.get("name", "Facebook Page"),
                "tasks": page.get("tasks", []),
            }
            for page in result.get("data", [])
        ],
    }


@router.post("/publish")
def publish_facebook_post(
    payload: dict = Body(...),
    db: Session = Depends(get_db),
):
    connection = get_connection(payload.get("connection_key", ""), db)

    page_id = str(payload.get("page_id", "")).strip()
    message = str(payload.get("message", "")).strip()

    if not page_id or not message:
        raise HTTPException(
            status_code=400,
            detail="Facebook Page ID and post message are required.",
        )

    pages = meta_request(
        "GET",
        "me/accounts",
        connection.access_token,
        {"fields": "id,name,access_token,tasks", "limit": 100},
    ).get("data", [])

    page = next((p for p in pages if p.get("id") == page_id), None)

    if not page or not page.get("access_token"):
        raise HTTPException(
            status_code=403,
            detail="Page not available. Reconnect Meta and check Page permissions.",
        )

    tasks = page.get("tasks", [])

    if tasks and not any(
        task in tasks for task in ("CREATE_CONTENT", "MANAGE")
    ):
        raise HTTPException(
            status_code=403,
            detail="Your Facebook account lacks permission to publish to this Page.",
        )

    result = meta_request(
        "POST",
        f"{page_id}/feed",
        page["access_token"],
        data={"message": message},
    )

    return {
        "status": "success",
        "page_id": page_id,
        "post_id": result.get("id"),
        "message": "Facebook post published successfully.",
    }


# ---------------------------------------------------------
# Ad accounts
# ---------------------------------------------------------

@router.get("/ad-accounts")
def get_ad_accounts(
    connection_key: str,
    db: Session = Depends(get_db),
):
    connection = get_connection(connection_key, db)

    result = meta_request(
        "GET",
        "me/adaccounts",
        connection.access_token,
        {
            "fields": "id,name,account_id,account_status,currency",
            "limit": 100,
        },
    )

    return {
        "status": "success",
        "ad_accounts": result.get("data", []),
    }


# ---------------------------------------------------------
# Meta campaigns with platform detection
# ---------------------------------------------------------

@router.get("/campaigns")
def get_meta_campaigns(
    connection_key: str,
    ad_account_id: str,
    db: Session = Depends(get_db),
):
    connection = get_connection(connection_key, db)
    account_id = normalize_account_id(ad_account_id)

    result = meta_request(
        "GET",
        f"{account_id}/campaigns",
        connection.access_token,
        {
            "fields": (
                "id,name,objective,status,effective_status,"
                "daily_budget,lifetime_budget,start_time,stop_time"
            ),
            "limit": 100,
        },
    )

    campaigns = []

    for item in result.get("data", []):
        budget_minor_units = (
            int(item.get("lifetime_budget") or 0)
            or int(item.get("daily_budget") or 0)
        )

        start_date = (item.get("start_time") or "")[:10] or None
        end_date = (item.get("stop_time") or "")[:10] or None

        campaigns.append(
            {
                "id": item["id"],
                "campaign_name": item.get("name", "Unnamed campaign"),
                "product_service": "",
                "platform": get_campaign_platform(
                    item["id"],
                    connection.access_token,
                ),
                "goal": item.get("objective", "Unknown"),
                "target_audience": "",
                "budget": budget_minor_units / 100,
                "start_date": start_date,
                "end_date": end_date,
                "status": item.get(
                    "effective_status",
                    item.get("status", "UNKNOWN"),
                ),
            }
        )

    return {
        "status": "success",
        "campaigns": campaigns,
        "paging": result.get("paging"),
    }


# ---------------------------------------------------------
# Import Meta campaign into the local workspace
# ---------------------------------------------------------

@router.post("/campaigns/{meta_campaign_id}/import")
def import_meta_campaign(
    meta_campaign_id: str,
    user_id: int,
    connection_key: str,
    ad_account_id: str,
    db: Session = Depends(get_db),
):
    connection = get_connection(connection_key, db)

    if connection.user_id != user_id:
        raise HTTPException(status_code=403, detail="User mismatch.")

    account_id = normalize_account_id(ad_account_id)

    item = get_meta_campaign(
        meta_campaign_id,
        connection.access_token,
        account_id,
    )

    description = (
        f"Meta campaign ID: {meta_campaign_id}; "
        f"Ad account: {account_id}"
    )

    existing = (
        db.query(Campaign)
        .filter(
            Campaign.user_id == user_id,
            Campaign.description == description,
        )
        .first()
    )

    if existing:
        return {
            "status": "already_imported",
            "campaign_id": existing.id,
            "message": "Campaign already exists in your workspace.",
        }

    start_date, end_date = parse_campaign_dates(item)

    campaign = Campaign(
        user_id=user_id,
        campaign_name=item.get("name", "Imported Meta campaign"),
        product_service="",
        platform=get_campaign_platform(
            meta_campaign_id,
            connection.access_token,
        ),
        goal=item.get("objective", "Unknown"),
        target_audience="",
        budget=0,
        start_date=start_date,
        end_date=end_date,
        description=description,
        status=item.get(
            "effective_status",
            item.get("status", "UNKNOWN"),
        ),
    )

    try:
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not import the Meta campaign into your workspace.",
        )

    return {
        "status": "success",
        "campaign_id": campaign.id,
        "campaign_name": campaign.campaign_name,
        "platform": campaign.platform,
    }


# ---------------------------------------------------------
# Create a Meta campaign (created paused for safety)
# ---------------------------------------------------------

@router.post("/campaigns/create")
def create_meta_campaign(
    payload: dict = Body(...),
    db: Session = Depends(get_db),
):
    connection = get_connection(payload.get("connection_key", ""), db)
    account_id = normalize_account_id(payload.get("ad_account_id", ""))

    name = str(payload.get("name", "")).strip()
    objective = payload.get("objective", "OUTCOME_TRAFFIC")

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Campaign name is required.",
        )

    result = meta_request(
        "POST",
        f"{account_id}/campaigns",
        connection.access_token,
        data={
            "name": name,
            "objective": objective,
            "status": "PAUSED",
            "special_ad_categories": "[]",
        },
    )

    return {
        "status": "success",
        "campaign_id": result.get("id"),
        "message": "Campaign created in PAUSED status.",
    }


# ---------------------------------------------------------
# Update a Meta campaign's status
# ---------------------------------------------------------

@router.post("/campaigns/{meta_campaign_id}/status")
def update_meta_campaign_status(
    meta_campaign_id: str,
    payload: dict = Body(...),
    db: Session = Depends(get_db),
):
    connection = get_connection(payload.get("connection_key", ""), db)

    status = str(payload.get("status", "")).upper()

    if status not in {"ACTIVE", "PAUSED"}:
        raise HTTPException(
            status_code=400,
            detail="Status must be ACTIVE or PAUSED.",
        )

    account_id = payload.get("ad_account_id")

    if not account_id:
        raise HTTPException(
            status_code=400,
            detail="Ad account ID is required.",
        )

    # Verify the campaign belongs to the selected account.
    get_meta_campaign(
        meta_campaign_id,
        connection.access_token,
        account_id,
    )

    result = meta_request(
        "POST",
        meta_campaign_id,
        connection.access_token,
        data={"status": status},
    )

    return {
        "status": "success",
        "campaign_id": meta_campaign_id,
        "meta_response": result,
    }


# ---------------------------------------------------------
# Campaign insights
# ---------------------------------------------------------

@router.get("/insights")
def get_meta_insights(
    connection_key: str,
    ad_account_id: str,
    date_preset: str = "last_30d",
    db: Session = Depends(get_db),
):
    allowed_presets = {
        "today",
        "yesterday",
        "last_7d",
        "last_14d",
        "last_30d",
        "this_month",
        "last_month",
        "maximum",
    }

    if date_preset not in allowed_presets:
        raise HTTPException(
            status_code=400,
            detail="Unsupported date preset.",
        )

    connection = get_connection(connection_key, db)

    result = meta_request(
        "GET",
        f"{normalize_account_id(ad_account_id)}/insights",
        connection.access_token,
        params={
            "fields": (
                "campaign_id,campaign_name,impressions,reach,clicks,"
                "spend,ctr,cpc,cpm,actions"
            ),
            "level": "campaign",
            "date_preset": date_preset,
            "limit": 100,
        },
    )

    return {
        "status": "success",
        "date_preset": date_preset,
        "insights": result.get("data", []),
        "paging": result.get("paging"),
    }
