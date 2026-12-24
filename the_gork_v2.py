"""Private offline research dashboard."""
import os
import secrets
import hmac
from functools import wraps
from threading import Lock
from flask import Flask, jsonify, request, session, render_template
from werkzeug.security import check_password_hash
from core.fairness import verify
from core.risk import report
from core.legendary import report as legendary_report

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.update(SECRET_KEY=os.environ.get("GORK_SESSION_SECRET") or secrets.token_hex(32),
        SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
        MAX_CONTENT_LENGTH=8192, PERMANENT_SESSION_LIFETIME=900)
    password_hash = os.environ.get("GORK_PASSWORD_HASH", "")
    username = os.environ.get("GORK_USERNAME", "")
    guard = Lock()
    attempts = []
    import time

    def protected(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get("authenticated"):
                return jsonify(error="Authentication required"), 401
            if request.method == "POST" and not hmac.compare_digest(
                    request.headers.get("X-CSRF-Token", ""), session.get("csrf", "!")):
                return jsonify(error="Invalid CSRF token"), 403
            return fn(*args, **kwargs)
        return wrapped

    @app.get("/health")
    def health():
        return jsonify(mode="offline", real_money=False)

    @app.get("/")
    def home():
        return render_template("offline.html")

    @app.post("/login")
    def login():
        if not username or not password_hash:
            return jsonify(error="Local authentication not configured"), 503
        with guard:
            now = time.monotonic()
            attempts[:] = [t for t in attempts if now-t < 60]
            if len(attempts) >= 5:
                return jsonify(error="Retry later"), 429
            attempts.append(now)
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or set(data) != {"username", "password"}:
            return jsonify(error="Invalid credentials"), 401
        user, pw = data["username"], data["password"]
        if not isinstance(user,str) or not isinstance(pw,str) or len(pw)>256:
            return jsonify(error="Invalid credentials"), 401
        if not check_password_hash(password_hash,pw) or not hmac.compare_digest(user.encode(),username.encode()):
            return jsonify(error="Invalid credentials"), 401
        session.clear()
        session.permanent = True
        session["authenticated"] = True
        session["csrf"] = secrets.token_hex(32)
        return jsonify(csrf=session["csrf"])

    @app.post("/logout")
    @protected
    def logout():
        session.clear()
        return jsonify(success=True)

    @app.post("/api/v1/history/verify")
    @protected
    def historical():
        try:
            return jsonify(verify(request.get_json(silent=True)))
        except ValueError:
            return jsonify(error="Invalid historical record"), 400

    job = Lock()
    @app.post("/api/v1/risk")
    @protected
    def risk():
        if not job.acquire(blocking=False):
            return jsonify(error="Research job busy"), 429
        try:
            return jsonify(report())
        finally:
            job.release()

    @app.post("/api/v1/legendary")
    @protected
    def legendary():
        if request.get_json(silent=True) != {}:
            return jsonify(error="Fixed study accepts no parameters"), 400
        if not job.acquire(blocking=False):
            return jsonify(error="Research job busy"), 429
        try:
            return jsonify(legendary_report())
        finally:
            job.release()

    @app.get("/offline.css")
    def stylesheet():
        from flask import send_from_directory
        return send_from_directory(app.root_path+"/static/css", "offline.css")

    @app.route("/<path:path>", methods=["GET","POST","PUT","PATCH","DELETE"])
    def disabled(path):
        return jsonify(error="Legacy endpoint disabled"), 410

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Content-Security-Policy"]="default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
        return response

    @app.get("/offline.js")
    def script():
        from flask import send_from_directory
        return send_from_directory(app.root_path+"/static/js","offline.js")
    return app

app = create_app()
if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5001,debug=False)
