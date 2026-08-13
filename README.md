# SmartStudy AI V2 — College Project

## Run
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python run.py
```
Open http://127.0.0.1:5000

Default `AI_PROVIDER=demo`, so it runs without API credits. Optional providers: `openai` or local `ollama`.

## Concepts to learn
- `run.py`: application entry point
- `config.py`: environment/configuration
- `app/__init__.py`: Flask app factory, extensions, blueprint registration
- `app/models.py`: SQLAlchemy ORM tables and relationships
- `app/routes/auth.py`: registration, login, logout
- `app/routes/dashboard.py`: protected dashboard, upload, document, delete
- `app/services/pdf_service.py`: PDF -> text
- `app/services/ai_service.py`: provider abstraction (demo/OpenAI/Ollama)
- `templates/`: Jinja server-rendered HTML
- `static/js/app.js`: tabs and quiz interaction
- `static/css/style.css`: UI

## GitHub safety
Never upload `.env`, `instance/*.db`, or `uploads/*.pdf`. `.gitignore` is already included.
