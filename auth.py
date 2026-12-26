import os
import secrets

import click
from flask import abort, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash


def init_auth(app, db):
    app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    class User(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(50), unique=True, nullable=False)
        password_hash = db.Column(db.String(255), nullable=False)
        role = db.Column(db.String(10), nullable=False)

    with app.app_context():
        db.create_all()  # adds the user table, keeps existing data

    def add_user(username, password, role):
        db.session.add(User(username=username, role=role,
                            password_hash=generate_password_hash(password)))
        db.session.commit()

    def find(username):
        return User.query.filter_by(username=username).first()

    @app.route("/login", methods=["GET", "POST"])
    def login():
        message = ""
        if request.method == "POST":
            username = request.form.get("username", "").strip().upper()
            password = request.form.get("password", "")
            role = request.form.get("role")
            user = find(username)
            if request.form.get("action") == "register":
                if role != "student":
                    message = "Driver accounts are created by the admin"
                elif not 3 <= len(username) <= 50 or len(password) < 6:
                    message = "Enter a roll number and a password of 6+ characters"
                elif user:
                    message = "That roll number is already registered"
                else:
                    add_user(username, password, "student")
                    message = "Registered. Now log in."
            elif user and user.role == role and check_password_hash(user.password_hash, password):
                session.clear()
                session["role"] = role
                return redirect("/driver" if role == "driver" else "/")
            else:
                message = "Wrong username, password or role"
        return render_template("login.html", message=message)

    @app.get("/logout")
    def logout():
        session.clear()
        return redirect("/login")

    @app.before_request
    def protect():
        path, role = request.path, session.get("role")
        if path in ("/login", "/logout") or path.startswith("/static/"):
            return
        if path.startswith("/api/"):
            if not role or (request.method == "POST" and role != "driver"):
                abort(401)
        elif not role or (path == "/driver" and role != "driver"):
            return redirect("/login")

    @app.cli.command("add-driver")
    @click.argument("username")
    @click.password_option()
    def add_driver(username, password):
        username = username.upper()
        if find(username):
            raise SystemExit("That username already exists")
        add_user(username, password, "driver")
        print("Driver added")
