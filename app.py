import sqlite3

from flask import Flask, request


app = Flask(__name__)


@app.after_request
def security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; form-action 'self'"
    )
    return response


@app.get("/")
def home():
    return "<h1>DevSecOps demo</h1>"

@app.get("/user")
def user():
    name = request.args.get("name")
    db = sqlite3.connect("demo.db")
    return str(db.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall())
