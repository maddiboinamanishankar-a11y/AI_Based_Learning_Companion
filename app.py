from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import sqlite3, random, re, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "ai-learning-companion-demo-key"
DB = "learning.db"

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS progress(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        subject TEXT,
        score INTEGER,
        total INTEGER,
        created_at TEXT)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        content TEXT,
        created_at TEXT)""")
    conn.commit()
    conn.close()

def ai_answer(message):
    text = message.lower().strip()
    knowledge = {
        "python": "Python is a high-level programming language known for simple syntax. Start with variables, conditions, loops, functions, lists and dictionaries.",
        "machine learning": "Machine Learning allows computers to learn patterns from data. Common types are supervised, unsupervised and reinforcement learning.",
        "artificial intelligence": "Artificial Intelligence is the field of building systems that perform tasks requiring human-like intelligence, such as reasoning, language understanding and prediction.",
        "cloud computing": "Cloud computing provides computing resources such as servers, storage and databases over the internet. Common models are IaaS, PaaS and SaaS.",
        "database": "A database stores and organizes data. SQL databases use tables, rows and columns, while NoSQL databases use flexible structures such as documents.",
        "html": "HTML provides the structure of a web page using elements such as headings, paragraphs, links, forms and tables.",
        "css": "CSS controls the presentation of HTML pages, including layout, spacing, fonts, borders and responsive design.",
        "javascript": "JavaScript adds behavior and interactivity to web pages. It supports variables, functions, events, objects and asynchronous programming.",
        "operating system": "An operating system manages hardware and software resources. Examples include Windows, Linux, macOS and Android.",
        "computer networks": "Computer networking connects devices to exchange data. Important concepts include IP addresses, protocols, routing, TCP/IP and DNS."
    }
    for key, value in knowledge.items():
        if key in text:
            return value
    if any(x in text for x in ["hello", "hi", "hey"]):
        return "Hello! I am your AI Learning Companion. Ask me about Python, AI, ML, cloud computing, databases, networks or web development."
    if "study plan" in text or "schedule" in text:
        return "Try this plan: 25 minutes concept learning, 20 minutes examples, 10 minutes quiz, 5 minutes revision. Repeat for two focused sessions."
    if "exam" in text:
        return "For exams, divide the syllabus into small topics, study important concepts first, practice previous questions, and revise using short notes."
    return "I can help you learn. Try asking: 'What is Python?', 'Explain machine learning', 'Give me a study plan', or 'What is cloud computing?'"

QUESTIONS = {
    "Python": [
        ("Which symbol starts a Python comment?", ["#", "//", "/*", "--"], 0),
        ("Which keyword defines a function in Python?", ["func", "def", "function", "define"], 1),
        ("Which data type stores key-value pairs?", ["list", "tuple", "set", "dictionary"], 3),
        ("Which function displays output?", ["input()", "show()", "print()", "display()"], 2),
        ("Which keyword is used for a condition?", ["if", "when", "check", "case"], 0)
    ],
    "AI": [
        ("What does AI stand for?", ["Automated Internet", "Artificial Intelligence", "Advanced Input", "Applied Interface"], 1),
        ("Which is an AI application?", ["Face recognition", "Keyboard", "USB cable", "Monitor"], 0),
        ("NLP mainly deals with?", ["Networks", "Natural language", "Numbers", "Power"], 1),
        ("Machine learning learns patterns from?", ["Data", "Cables", "Screens", "Printers"], 0),
        ("A chatbot can use AI for?", ["Conversation", "Charging", "Printing", "Cooling"], 0)
    ],
    "Cloud": [
        ("SaaS stands for?", ["Software as a Service", "Storage as a System", "Server as a Software", "System as a Service"], 0),
        ("Which is a cloud storage service?", ["Google Drive", "Notepad", "Calculator", "Paint"], 0),
        ("IaaS provides?", ["Infrastructure", "Only apps", "Only documents", "Only email"], 0),
        ("Cloud computing commonly uses?", ["Internet", "Only USB", "Only CDs", "Only printers"], 0),
        ("Which is a cloud platform?", ["AWS", "BIOS", "CPU", "RAM"], 0)
    ]
}

@app.route("/")
def index():
    user = session.get("user")
    return render_template("index.html", user=user)

@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name","").strip()
    email = request.form.get("email","").strip().lower()
    password = request.form.get("password","")
    if not name or not email or not password:
        return render_template("index.html", error="Please fill all fields.")
    conn = db()
    try:
        cur = conn.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)", (name,email,password))
        conn.commit()
        session["user"] = {"id": cur.lastrowid, "name": name, "email": email}
    except sqlite3.IntegrityError:
        conn.close()
        return render_template("index.html", error="Email already registered.")
    conn.close()
    return redirect(url_for("dashboard"))

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email","").strip().lower()
    password = request.form.get("password","")
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email,password)).fetchone()
    conn.close()
    if not user:
        return render_template("index.html", error="Invalid email or password.")
    session["user"] = {"id": user["id"], "name": user["name"], "email": user["email"]}
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

def require_user():
    return session.get("user")

@app.route("/dashboard")
def dashboard():
    user = require_user()
    if not user:
        return redirect(url_for("index"))
    conn = db()
    rows = conn.execute("SELECT * FROM progress WHERE user_id=? ORDER BY id DESC", (user["id"],)).fetchall()
    conn.close()
    total = sum(r["total"] for r in rows)
    scored = sum(r["score"] for r in rows)
    avg = round(scored / total * 100, 1) if total else 0
    return render_template("dashboard.html", user=user, rows=rows, average=avg)

@app.route("/chat")
def chat():
    if not require_user():
        return redirect(url_for("index"))
    return render_template("chat.html", user=require_user())

@app.route("/api/chat", methods=["POST"])
def api_chat():
    if not require_user():
        return jsonify({"answer":"Please login first."}), 401
    data = request.get_json() or {}
    return jsonify({"answer": ai_answer(data.get("message",""))})

@app.route("/quiz")
def quiz():
    if not require_user():
        return redirect(url_for("index"))
    subject = request.args.get("subject","Python")
    if subject not in QUESTIONS:
        subject = "Python"
    qs = QUESTIONS[subject]
    return render_template("quiz.html", user=require_user(), subject=subject, questions=qs)

@app.route("/submit_quiz", methods=["POST"])
def submit_quiz():
    user = require_user()
    if not user:
        return redirect(url_for("index"))
    subject = request.form.get("subject", "Python")
    qs = QUESTIONS.get(subject, QUESTIONS["Python"])
    score = 0
    for i, q in enumerate(qs):
        selected = request.form.get(f"q{i}")
        if selected is not None and selected.isdigit() and int(selected) == q[2]:
            score += 1
    conn = db()
    conn.execute("INSERT INTO progress(user_id,subject,score,total,created_at) VALUES(?,?,?,?,?)",
                 (user["id"],subject,score,len(qs),datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()
    return render_template("result.html", user=user, subject=subject, score=score, total=len(qs))

@app.route("/notes", methods=["GET","POST"])
def notes():
    user = require_user()
    if not user:
        return redirect(url_for("index"))
    conn = db()
    if request.method == "POST":
        title = request.form.get("title","").strip()
        content = request.form.get("content","").strip()
        if title and content:
            conn.execute("INSERT INTO notes(user_id,title,content,created_at) VALUES(?,?,?,?)",
                         (user["id"],title,content,datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.commit()
    rows = conn.execute("SELECT * FROM notes WHERE user_id=? ORDER BY id DESC", (user["id"],)).fetchall()
    conn.close()
    return render_template("notes.html", user=user, notes=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
