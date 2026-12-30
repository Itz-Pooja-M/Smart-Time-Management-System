from datetime import date, datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import case

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-before-production"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///student_planner.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    subject = db.Column(db.String(100), default="")
    due_date = db.Column(db.Date, nullable=False)
    due_time = db.Column(db.String(5), default="23:59")
    duration = db.Column(db.Integer, default=60)
    priority = db.Column(db.String(20), default="Medium")
    status = db.Column(db.String(20), default="To do")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Schedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    day = db.Column(db.String(12), nullable=False)
    start_time = db.Column(db.String(5), nullable=False)
    end_time = db.Column(db.String(5), nullable=False)
    category = db.Column(db.String(30), default="Class")

@app.context_processor
def inject_today():
    return {"today": date.today()}

@app.route("/")
def dashboard():
    tasks = Task.query.order_by(Task.due_date.asc(), Task.due_time.asc()).all()
    total = len(tasks)
    completed = sum(t.status == "Done" for t in tasks)
    pending = sum(t.status == "To do" for t in tasks)
    working = sum(t.status == "In progress" for t in tasks)
    overdue = sum(t.status != "Done" and t.due_date < date.today() for t in tasks)
    upcoming = [t for t in tasks if t.status != "Done"][:6]
    return render_template("dashboard.html", tasks=tasks, upcoming=upcoming,
                           total=total, completed=completed, pending=pending,
                           working=working, overdue=overdue)

@app.route("/tasks", methods=["GET", "POST"])
def tasks():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Please enter a task title.", "error")
            return redirect(url_for("tasks"))
        try:
            due = date.fromisoformat(request.form["due_date"])
        except (KeyError, ValueError):
            flash("Choose a valid due date.", "error")
            return redirect(url_for("tasks"))
        task = Task(
            title=title,
            subject=request.form.get("subject", "").strip(),
            due_date=due,
            due_time=request.form.get("due_time", "23:59"),
            duration=max(5, int(request.form.get("duration", 60))),
            priority=request.form.get("priority", "Medium"),
        )
        db.session.add(task)
        db.session.commit()
        flash("Task added to your planner.", "success")
        return redirect(url_for("tasks"))
    status_filter = request.args.get("status", "All")
    query = Task.query
    if status_filter != "All":
        query = query.filter_by(status=status_filter)
    all_tasks = query.order_by(Task.due_date.asc(), Task.due_time.asc()).all()
    return render_template("tasks.html", tasks=all_tasks, status_filter=status_filter)

@app.post("/tasks/<int:task_id>/status")
def update_status(task_id):
    task = Task.query.get_or_404(task_id)
    status = request.form.get("status")
    if status in {"To do", "In progress", "Done"}:
        task.status = status
        db.session.commit()
        flash("Task status updated.", "success")
    return redirect(request.referrer or url_for("tasks"))

@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks"))

@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    if request.method == "POST":
        item = Schedule(
            title=request.form["title"].strip(),
            day=request.form["day"],
            start_time=request.form["start_time"],
            end_time=request.form["end_time"],
            category=request.form.get("category", "Class")
        )
        db.session.add(item)
        db.session.commit()
        flash("Schedule item added.", "success")
        return redirect(url_for("schedule"))
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    items = Schedule.query.order_by(Schedule.start_time).all()
    return render_template("schedule.html", days=days, items=items)

@app.post("/schedule/<int:item_id>/delete")
def delete_schedule(item_id):
    item = Schedule.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash("Schedule item removed.", "success")
    return redirect(url_for("schedule"))

@app.route("/progress")
def progress():
    tasks = Task.query.order_by(Task.due_date.asc()).all()
    completed = [t for t in tasks if t.status == "Done"]
    pending = [t for t in tasks if t.status == "To do"]
    working = [t for t in tasks if t.status == "In progress"]
    overdue = [t for t in tasks if t.status != "Done" and t.due_date < date.today()]
    total = len(tasks)
    percent = round(len(completed) * 100 / total) if total else 0
    return render_template("progress.html", tasks=tasks, completed=completed,
                           pending=pending, working=working, overdue=overdue,
                           total=total, percent=percent)

@app.route("/api/tasks")
def api_tasks():
    tasks = Task.query.order_by(Task.due_date).all()
    return jsonify([{
        "id": t.id, "title": t.title, "subject": t.subject,
        "due_date": t.due_date.isoformat(), "priority": t.priority,
        "status": t.status
    } for t in tasks])

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
