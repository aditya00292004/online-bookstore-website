from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"

def get_db():
    return sqlite3.connect("database.db")

# Create tables
def create_tables():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        book_name TEXT
    )
    """)

    db.commit()

create_tables()

@app.route("/", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users VALUES (NULL, ?, ?, ?)",
                       (username, email, password))
        db.commit()

        return redirect("/login")

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                       (username, password))
        user = cursor.fetchone()

        if user:
            session["username"] = username
            return redirect("/books")

    return render_template("login.html")

@app.route("/books", methods=["GET", "POST"])
def books():
    if "username" not in session:
        return redirect("/login")

    if request.method == "POST":
        book_name = request.form["book"]
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO purchases VALUES (NULL, ?, ?)",
                       (session["username"], book_name))
        db.commit()

    return render_template("books.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)
