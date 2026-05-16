# Healthcare Project (Django)

A Django-based healthcare application with features such as authentication, appointment management, predictions, prescriptions, chat, and more.

## Tech Stack
- Python
- Django
- SQLite (default)
- HTML/CSS/JS templates

## Prerequisites
- Python 3.x
- pip

## Setup (Local)

### 1) Create & activate a virtual environment
```bat
cd "c:/Users/asus/OneDrive/Desktop/Django learning/Healthcare Project"
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies
If you have a `requirements.txt`, run:
```bat
pip install -r requirements.txt
```

### 3) Apply migrations
```bat
python manage.py makemigrations
python manage.py migrate
```

### 4) Run the server
```bat
python manage.py runserver
```

Open:
- http://127.0.0.1:8000/

## Media / Uploads
This project uses the `media/` folder for uploaded/generated files. Ensure you have it available locally.

## Environment Variables
If you use environment variables, create a `.env` file locally (the project `.gitignore` ignores it).

## GitHub Notes
- This repository intentionally excludes large/binary ML artifacts and generated model/vector files using `.gitignore`.
- If you need to run ML features locally, you may need to regenerate or provide the excluded artifacts.

## Project Structure (high level)
- `manage.py` - Django entry point
- `healthcare_project/` - project settings, URLs, WSGI/ASGI
- `healthcare_app/` - main application (models, views, templates, static)
- `ml_model/` - ML training/inference utilities
- `model/` - model artifacts (may be ignored by git depending on size)

## License
Add your license information here.

