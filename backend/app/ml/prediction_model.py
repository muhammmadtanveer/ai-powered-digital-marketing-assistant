import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)


# =========================
# PATHS
# =========================

BASE_DIR = os.path.dirname(__file__)

DATA_PATH = os.path.join(
    BASE_DIR,
    "../../data/Social_Media_Advertising.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "campaign_prediction_model.pkl"
)


# =========================
# DATA PREPARATION
# =========================

def load_and_prepare_data():

    df = pd.read_csv(DATA_PATH)

    # Convert Duration
    df["Duration"] = (
        df["Duration"]
        .astype(str)
        .str.extract(r"(\d+)")[0]
        .astype(float)
    )

    # Convert Acquisition Cost
    df["Acquisition_Cost"] = (
        df["Acquisition_Cost"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )

    # Convert ROI
    df["ROI"] = pd.to_numeric(
        df["ROI"],
        errors="coerce"
    )

    # Convert Conversion Rate
    df["Conversion_Rate"] = pd.to_numeric(
        df["Conversion_Rate"],
        errors="coerce"
    )

    # Remove invalid rows
    df = df.dropna(
        subset=[
            "ROI",
            "Conversion_Rate"
        ]
    )

    # =========================
    # CREATE SUCCESS LABEL
    # =========================

    roi_threshold = df["ROI"].median()

    conversion_threshold = (
        df["Conversion_Rate"].median()
    )

    df["Success"] = (
        (df["ROI"] >= roi_threshold) &
        (df["Conversion_Rate"] >= conversion_threshold)
    ).astype(int)

    # =========================
    # FEATURES
    # =========================

    features = [
        "Acquisition_Cost",
        "Duration",
        "Channel_Used",
        "Campaign_Goal"
    ]

    X = df[features]
    y = df["Success"]

    return X, y


# =========================
# TRAIN MODEL
# =========================

def train_model():

    print("\n==============================")
    print("Training Campaign Prediction Model")
    print("==============================")

    X, y = load_and_prepare_data()

    print("Total records:", len(X))
    print("Successful campaigns:", int(y.sum()))
    print("Unsuccessful campaigns:", int((y == 0).sum()))

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    numerical_features = [
        "Acquisition_Cost",
        "Duration"
    ]

    categorical_features = [
        "Channel_Used",
        "Campaign_Goal"
    ]

    numerical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median")
            ),
            (
                "scaler",
                StandardScaler()
            )
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="most_frequent"
                )
            ),
            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore"
                )
            )
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numerical_pipeline,
                numerical_features
            ),
            (
                "categorical",
                categorical_pipeline,
                categorical_features
            )
        ]
    )

    # =========================
    # LOGISTIC REGRESSION
    # =========================

    logistic_model = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42
                )
            )
        ]
    )

    print("\nTraining Logistic Regression...")

    logistic_model.fit(
        X_train,
        y_train
    )

    logistic_predictions = (
        logistic_model.predict(X_test)
    )

    logistic_probabilities = (
        logistic_model.predict_proba(X_test)[:, 1]
    )

    logistic_accuracy = accuracy_score(
        y_test,
        logistic_predictions
    )

    logistic_precision = precision_score(
        y_test,
        logistic_predictions,
        zero_division=0
    )

    logistic_recall = recall_score(
        y_test,
        logistic_predictions,
        zero_division=0
    )

    logistic_f1 = f1_score(
        y_test,
        logistic_predictions,
        zero_division=0
    )

    logistic_auc = roc_auc_score(
        y_test,
        logistic_probabilities
    )

    # =========================
    # RANDOM FOREST
    # =========================

    random_forest_model = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor
            ),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=100,
                    max_depth=12,
                    random_state=42,
                    n_jobs=-1
                )
            )
        ]
    )

    print("\nTraining Random Forest...")

    random_forest_model.fit(
        X_train,
        y_train
    )

    rf_predictions = (
        random_forest_model.predict(X_test)
    )

    rf_probabilities = (
        random_forest_model.predict_proba(X_test)[:, 1]
    )

    rf_accuracy = accuracy_score(
        y_test,
        rf_predictions
    )

    rf_precision = precision_score(
        y_test,
        rf_predictions,
        zero_division=0
    )

    rf_recall = recall_score(
        y_test,
        rf_predictions,
        zero_division=0
    )

    rf_f1 = f1_score(
        y_test,
        rf_predictions,
        zero_division=0
    )

    rf_auc = roc_auc_score(
        y_test,
        rf_probabilities
    )

    # =========================
    # DISPLAY RESULTS
    # =========================

    print("\n==============================")
    print("MODEL COMPARISON")
    print("==============================")

    print("\nLogistic Regression")
    print("Accuracy :", round(logistic_accuracy, 4))
    print("Precision:", round(logistic_precision, 4))
    print("Recall   :", round(logistic_recall, 4))
    print("F1 Score :", round(logistic_f1, 4))
    print("ROC-AUC  :", round(logistic_auc, 4))

    print("\nRandom Forest")
    print("Accuracy :", round(rf_accuracy, 4))
    print("Precision:", round(rf_precision, 4))
    print("Recall   :", round(rf_recall, 4))
    print("F1 Score :", round(rf_f1, 4))
    print("ROC-AUC  :", round(rf_auc, 4))

    # Select model using ROC-AUC
    if rf_auc >= logistic_auc:

        best_model = random_forest_model
        best_model_name = "Random Forest"
        best_auc = rf_auc

    else:

        best_model = logistic_model
        best_model_name = "Logistic Regression"
        best_auc = logistic_auc

    # Save model
    joblib.dump(
        best_model,
        MODEL_PATH
    )

    print("\n==============================")
    print("BEST MODEL")
    print("==============================")

    print("Model:", best_model_name)
    print("ROC-AUC:", round(best_auc, 4))

    print("\nModel saved to:")
    print(MODEL_PATH)

    return best_model


# =========================
# LOAD MODEL
# =========================

def get_model():

    if not os.path.exists(MODEL_PATH):

        return train_model()

    return joblib.load(
        MODEL_PATH
    )


# =========================
# PREDICT CAMPAIGN
# =========================

def predict_campaign(
    budget,
    duration,
    platform,
    goal
):

    model = get_model()

    campaign = pd.DataFrame(
        [
            {
                "Acquisition_Cost":
                    float(budget),

                "Duration":
                    float(duration),

                "Channel_Used":
                    platform,

                "Campaign_Goal":
                    goal
            }
        ]
    )

    probability = (
        model.predict_proba(campaign)[0][1]
    )

    probability = round(
        probability * 100,
        2
    )

    if probability >= 70:

        risk = "Low"

    elif probability >= 40:

        risk = "Medium"

    else:

        risk = "High"

    return {
        "success_probability":
            probability,

        "risk_level":
            risk
    }