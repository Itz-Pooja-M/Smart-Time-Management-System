# Smart Time Management System

A responsive student planner built with Python, Flask, SQLite, HTML, CSS and JavaScript.

## Features
- Dashboard with task counts and upcoming work
- Add tasks with subject, due date/time, duration and priority
- Update task status: To do, In progress, Done
- Delete tasks
- Weekly timetable entry management
- Progress view with completion percentage and overdue tasks
- SQLite persistence

## Run locally
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. In the terminal run:

```bash
python -m venv venv
```

Windows PowerShell:
```powershell
.env\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

4. Open http://127.0.0.1:5000

## Deploy on Render
1. Push the contents of this folder to a new GitHub repository.
2. In Render choose **New + → Web Service** and connect that repository.
3. Render detects `render.yaml`, or enter:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
4. Select the Free plan and deploy.
5. Render gives you a public `https://...onrender.com` URL.

Note: SQLite is suitable for a student prototype. On a free hosting instance, local files may not be durable across rebuilds/restarts. For persistent production data, attach a managed PostgreSQL database and update the database URI.
