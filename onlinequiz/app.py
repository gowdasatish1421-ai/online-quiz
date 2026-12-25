
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "quiz_secret_key"

questions = [
    {
        "question": "Python is a ______ language?",
        "options": ["Programming", "Markup", "Database", "None"],
        "answer": "Programming"
    },
    {
        "question": "Which company developed Python?",
        "options": ["Google", "Microsoft", "Python Software Foundation", "Apple"],
        "answer": "Python Software Foundation"
    },
    {
        "question": "Which symbol is used for comments in Python?",
        "options": ["//", "#", "/*", "<!--"],
        "answer": "#"
    },
    {
        "question": "Which function displays output in Python?",
        "options": ["input()", "print()", "display()", "show()"],
        "answer": "print()"
    },
    {
        "question": "Which data type stores True or False?",
        "options": ["int", "str", "bool", "float"],
        "answer": "bool"
    }
]


def create_database():
    conn = sqlite3.connect("quiz.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            score INTEGER
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/start", methods=["POST"])
def start():
    session["name"] = request.form["name"]
    session["score"] = 0
    session["number"] = 0
    session["questions"] = random.sample(questions, len(questions))
    return redirect(url_for("quiz"))


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if "name" not in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        selected = request.form.get("answer")
        current = session["questions"][session["number"]]

        if selected == current["answer"]:
            session["score"] += 1

        session["number"] += 1

    if session["number"] >= len(session["questions"]):
        return redirect(url_for("result"))

    current = session["questions"][session["number"]]

    return render_template(
        "quiz.html",
        question=current,
        number=session["number"] + 1
    )


@app.route("/result")
def result():
    if "name" not in session:
        return redirect(url_for("home"))

    name = session["name"]
    score = session["score"]

    conn = sqlite3.connect("quiz.db")
    conn.execute(
        "INSERT INTO results (name, score) VALUES (?, ?)",
        (name, score)
    )
    conn.commit()
    conn.close()

    session.clear()

    return render_template(
        "result.html",
        name=name,
        score=score,
        total=len(questions)
    )


@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect("quiz.db")

    data = conn.execute(
        "SELECT name, score FROM results ORDER BY score DESC LIMIT 10"
    ).fetchall()

    conn.close()

    return render_template("leaderboard.html", data=data)


if __name__ == "__main__":
    create_database()
    app.run(debug=True)
