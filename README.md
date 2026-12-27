# AI-Powered Digital Marketing Assistant

Final-year project (BS Information Technology, Shaheed Benazir Bhutto University) by Muhammad Tanveer with Hibba Iqbal and Muhammad Shazil, supervised by Dr. Ghulam Mustafa.

A web application that helps small businesses plan campaigns, generate marketing content with a local LLM, view campaign analytics, and get ML-based campaign performance predictions and recommendations.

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
