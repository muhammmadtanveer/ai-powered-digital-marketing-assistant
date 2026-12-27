# AI-Powered Digital Marketing Assistant

Final-year project (BS Information Technology, Shaheed Benazir Bhutto University) by Muhammad Tanveer with Hibba Iqbal and Muhammad Shazil, supervised by Dr. Ghulam Mustafa.

A web application that helps small businesses plan campaigns, generate marketing content with a local LLM, view campaign analytics, and get ML-based campaign performance predictions and recommendations.

## Demo

![Demo](docs/demo.svg)
*Dashboard walkthrough and ML campaign success prediction (demo data).*

## Screenshots

![Landing page](docs/screenshots/landing.svg)
*Landing page — product overview and entry point.*

![Dashboard](docs/screenshots/dashboard.svg)
*Marketing dashboard — campaign totals, spend and status at a glance (demo data).*

![Create campaign](docs/screenshots/create-campaign.svg)
*Create campaign — campaign information and strategy form.*

![Campaign analytics](docs/screenshots/analytics.svg)
*Campaign analytics — engagement metrics with an AI analytics insight (demo data).*

![Campaign success prediction](docs/screenshots/prediction.svg)
*Campaign success prediction — ML probability estimate from campaign details.*

![Campaign performance](docs/screenshots/performance.svg)
*Campaign performance and predicted success probability (demo data).*

## Stack

- **Backend:** FastAPI (Python), SQLAlchemy, PostgreSQL
- **AI content:** LangChain + Ollama (Llama 3.1, runs locally)
- **ML prediction:** scikit-learn
- **Frontend:** HTML, CSS, vanilla JavaScript

## Structure

```
backend/
  app/
    main.py          FastAPI entry point
    config.py        environment-based settings
    database.py      SQLAlchemy engine/session
    routes/          auth, campaigns, content, analytics, prediction, recommendations, reports
    models/          SQLAlchemy models
    schemas/         Pydantic schemas
    services/        business logic
    ai/              LangChain/Ollama content generation
    ml/              scikit-learn prediction model
  requirements.txt
frontend/            static HTML/CSS/JS pages (dashboard, campaigns, content generator, ...)
```

## Setup

1. Install PostgreSQL and create a database.
2. Install [Ollama](https://ollama.com) and pull the model: `ollama pull llama3.1`
3. Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env   # fill in your own values
uvicorn app.main:app --reload
```

4. Frontend: open `frontend/index.html` in a browser (or serve the folder with any static server). The API runs at `http://localhost:8000`, interactive docs at `/docs`.

## Notes

- All secrets are read from environment variables; see `.env.example`. Never commit a real `.env`.
- The trained model file and the training dataset are not included in this repository.
- Direct publishing to ad platforms via third-party APIs is outside the current scope; the system focuses on planning, content generation, analytics, prediction and recommendations.
- Related research in preparation: evidence-grounded AI marketing recommendations using campaign analytics and machine-learning predictions.

## Author

Muhammad Tanveer — [GitHub](https://github.com/muhammmadtanveer) · Founder, UpSkillz Solutions
