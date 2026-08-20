# AI-Based Learning Companion

A beginner-friendly mini project built with Python Flask and SQLite.

## Features
- Student registration and login
- AI-style learning chatbot
- Personalized study-plan suggestions
- Python, AI and Cloud quizzes
- Quiz score tracking
- Study notes
- Dashboard with average score
- Responsive web interface

## How to run in VS Code

1. Install Python 3.10 or newer.
2. Open this project folder in VS Code.
3. Open Terminal.
4. Create a virtual environment (optional):
   `python -m venv venv`
5. Activate it on Windows:
   `venv\Scripts\activate`
6. Install packages:
   `pip install -r requirements.txt`
7. Start the project:
   `python app.py`
8. Open the address shown in the terminal, normally:
   `http://127.0.0.1:5000`

## Important
This version uses a local rule-based AI tutor so it runs without an API key or paid AI service. For a more advanced version, an external LLM API can be connected later.

## Project structure

ai_learning_companion/
├── app.py
├── requirements.txt
├── README.md
├── learning.db (created automatically)
├── templates/
│   ├── index.html
│   ├── dashboard.html
│   ├── chat.html
│   ├── quiz.html
│   ├── result.html
│   └── notes.html
└── static/
    └── style.css
