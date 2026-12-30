# Exam Genius

Exam Genius is a local Flask and SQLite study-preparation app with accounts, study materials, a local multiple-choice question bank, timed practice exams, saved results, and profile management.

## Requirements

- Python 3.9 or newer
- PowerShell (Windows) or a terminal

## Run on Windows PowerShell

From the project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The SQLite database (`exam_genius.db`) and all tables are initialized automatically on startup. Set `EXAM_GENIUS_SECRET` to a private random value before using the app beyond a local demonstration.

## Features

- Email/name login, registration, hashed passwords, session-protected routes, and local password reset
- Per-user subject organization, topics, and saved study notes
- Offline question generation from curated Mathematics, Science, Computer Science, and History banks
- Fifteen-minute practice exams, question navigation, scoring, answer explanations, and persistent exam history
- Profile and password updates

Each new account starts with four editable starter subjects. Custom subjects can also use the local question banks; unknown subjects use the Computer Science bank as a fallback.
