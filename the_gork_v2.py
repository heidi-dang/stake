"""Private offline research dashboard."""
import os
import secrets
import hmac
from functools import wraps
from threading import Lock
from flask import Flask, jsonify, request, session, render_template
from flask.json.provider import DefaultJSONProvider
from werkzeug.security import check_password_hash
from core.fairness import verify
from core.execution_lab import exercise
from core.research_store import ResearchStore
from core.research_v3 import risk_report
import sqlite3
from stake_api.gateway import Gateway
from stake_api.history import PreviewError
from core.risk import report
from core.legendary import report as legendary_report
from core.cortex import analyze as cortex_analyze

class StrictJSONProvider(DefaultJSONProvider):
    @staticmethod
    def _unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    @staticmethod
    def _nonfinite(value):
        raise ValueError("Non-finite JSON value")

    def loads(self, value, **kwargs):
        kwargs["object_pairs_hook"] = self._unique
        kwargs["parse_constant"] = self._nonfinite
        return super().loads(value, **kwargs)


def create_app(*, session_clock=None):
    app = Flask(__name__, static_folder=None)
    app.json = StrictJSONProvider(app)
    app.config.update(SECRET_KEY=os.environ.get("GORK_SESSION_SECRET") or secrets.token_hex(32),
        SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
        MAX_CONTENT_LENGTH=8192, PERMANENT_SESSION_LIFETIME=900)
    password_hash = os.environ.get("GORK_PASSWORD_HASH", "")
    username = os.environ.get("GORK_USERNAME", "")
    guard = Lock()
    attempts = []
    active_sessions = {}  # Single-process local deployment; revoked on restart.
    session_guard = Lock()
    lifetime = 900
    import time

    def session_now():
        return time.monotonic() if session_clock is None else session_clock()

    def session_valid():
        sid = session.get("sid")
        if not isinstance(sid, str) or not session.get("authenticated"):
            return False
        with session_guard:
            expiry = active_sessions.get(sid, 0)
            if expiry <= session_now():
                active_sessions.pop(sid, None)
                return False
            return True

    def protected(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session_valid():
                return jsonify(error="Authentication required"), 401
            if request.method == "POST" and not hmac.compare_digest(
                    request.headers.get("X-CSRF-Token", "").encode(), session.get("csrf", "!").encode()):
                return jsonify(error="Invalid CSRF token"), 403
            return fn(*args, **kwargs)
        return wrapped

    @app.errorhandler(413)
    def oversized_request(_error):
        return jsonify(error="Request too large"), 413

    @app.get("/health")
    def health():
        return jsonify(mode="offline", real_money=False)

    @app.get("/")
    def home():
        return render_template("offline.html")

    @app.get("/api/v1/session")
    def current_session():
        if not session_valid():
            session.clear()
            return jsonify(authenticated=False)
        return jsonify(authenticated=True, csrf=session["csrf"])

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
        if not isinstance(user,str) or not isinstance(pw,str) or len(user)>256 or len(pw)>256:
            return jsonify(error="Invalid credentials"), 401
        try:
            valid = check_password_hash(password_hash,pw) and hmac.compare_digest(user.encode(),username.encode())
        except (UnicodeError, ValueError):
            valid = False
        if not valid:
            app.logger.info("Local authentication rejected")
            return jsonify(error="Invalid credentials"), 401
        app.logger.info("Local authentication succeeded")
        with session_guard:
            # Only one local authenticated session; a new login revokes the old one.
            active_sessions.clear()
            sid = secrets.token_hex(32)
            active_sessions[sid] = session_now() + lifetime
        session.clear()
        session["sid"] = sid
        session.permanent = True
        session["authenticated"] = True
        session["csrf"] = secrets.token_hex(32)
        return jsonify(csrf=session["csrf"])

    @app.post("/logout")
    @protected
    def logout():
        with session_guard:
            active_sessions.pop(session.get("sid"), None)
        session.clear()
        return jsonify(success=True)

    @app.post("/api/v1/history/verify")
    @protected
    def historical():
        try:
            return jsonify(verify(request.get_json(silent=True)))
        except ValueError:
            return jsonify(error="Invalid historical record"), 400

    gateway = Gateway()
    @app.get("/api/v1/history/diagnostics")
    @protected
    def history_diagnostics():
        return jsonify(gateway.diagnostics())

    @app.post("/api/v1/execution-lab")
    @protected
    def execution_lab():
        if request.get_json(silent=True)!={}:
            return jsonify(error="Fixed fixture accepts no parameters"),400
        return jsonify(exercise())

    @app.post("/api/v1/history/preview")
    @protected
    def history_preview():
        data=request.get_json(silent=True)
        if not isinstance(data,dict) or set(data)!={"id"}:
            return jsonify(error="Invalid historical request"),400
        try:
            return jsonify(gateway.preview(data["id"]))
        except PreviewError as e:
            return jsonify(error=str(e)),503

    job = Lock()
    @app.post("/api/v1/research-v3")
    @protected
    def research_v3():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("action"),str) or data.get("action") not in ("record","list","get","compare","benchmark"):
            return jsonify(error="Invalid research request"),400
        action = data["action"]
        keys = {"record":{"action"},"list":{"action"},"get":{"action","id"},
                "compare":{"action","first","second"},"benchmark":{"action"}}
        if set(data) != keys[action]:
            return jsonify(error="Invalid research fields"),400
        for k in keys[action]-{"action"}:
            if not isinstance(data[k],str) or len(data[k])!=64 or any(c not in "0123456789abcdef" for c in data[k]):
                return jsonify(error="Invalid experiment ID"),400
        if action == "benchmark":
            return jsonify(risk_report())
        path = os.environ.get("GORK_RESEARCH_DB")
        if not path:
            return jsonify(error="Research database not configured"),503
        if not job.acquire(blocking=False):
            return jsonify(error="Research job busy"),429
        try:
            store = ResearchStore(path)
            if action == "record":
                key = store.record(10000,42)
                return jsonify(id=key,result=store.get(key))
            if action == "list":
                return jsonify(records=store.recent())
            if action == "get":
                return jsonify(result=store.get(data["id"]))
            return jsonify(store.compare(data["first"],data["second"]))
        except KeyError:
            return jsonify(error="Experiment not found"),404
        except (ValueError,sqlite3.Error,OSError):
            return jsonify(error="Research storage unavailable"),503
        finally:
            job.release()

    from core.research_jobs import ResearchJobs
    from core.research_contract import ResearchConfig
    from core.experiment_store import ExperimentStore
    class ConfiguredStore:
        def save_experiment(self,result):
            path=os.environ.get("GORK_RESEARCH_DB")
            if not path:
                raise RuntimeError("Research database not configured")
            return ExperimentStore(path).save_experiment(result)
    journal = None
    journal_error = False
    if os.environ.get("GORK_RESEARCH_DB"):
        try:
            journal = ExperimentStore(os.environ["GORK_RESEARCH_DB"])
            journal.recover_interrupted_jobs()
        except (ValueError, sqlite3.Error, OSError):
            journal_error = True
            journal = None
            app.logger.error("Research journal unavailable")
    workers=ResearchJobs(ConfiguredStore(), journal=journal)
    app.extensions["research_jobs"] = workers

    @app.post("/api/v1/research-jobs")
    @protected
    def research_jobs():
        data=request.get_json(silent=True)
        if not isinstance(data,dict):
            return jsonify(error="Invalid request"),400
        action=data.get("action")
        if journal_error:
            return jsonify(error="Research storage unavailable"),503
        try:
            if action=="list" and set(data).issubset({"action","limit"}):
                if journal is None:
                    return jsonify(error="Research job journal not configured"),503
                return jsonify(jobs=journal.list_jobs(data.get("limit",20)))
            if action=="submit" and set(data)=={"action","config"}:
                if not isinstance(data["config"],dict):
                    raise ValueError("Invalid config")
                return jsonify(id=workers.submit(ResearchConfig(**data["config"]))),202
            if action not in ("status","cancel","discard") or set(data)!={"action","id"}:
                raise ValueError("Invalid fields")
            key=data["id"]
            if not isinstance(key,str) or len(key)!=32 or any(c not in "0123456789abcdef" for c in key):
                raise ValueError("Invalid ID")
            if action=="status":
                return jsonify(workers.status(key))
            if action=="cancel":
                return jsonify(cancelled=workers.cancel(key))
            workers.discard(key)
            return jsonify(discarded=True)
        except (ValueError,TypeError):
            return jsonify(error="Invalid job request"),400
        except KeyError:
            return jsonify(error="Job not found"),404
        except RuntimeError:
            return jsonify(error="Job capacity or state conflict"),409
        except (sqlite3.Error,OSError):
            return jsonify(error="Research storage unavailable"),503

    @app.post("/api/v1/verified-history")
    @protected
    def verified_history():
        from core.experiment_store import ExperimentStore
        data=request.get_json(silent=True)
        if not isinstance(data,dict):
            return jsonify(error="Invalid request"),400
        action=data.get("action")
        if action=="list" and set(data).issubset({"action","limit","offset"}):
            limit, offset = data.get("limit",20), data.get("offset",0)
            if type(limit) is not int or not 1 <= limit <= 100 or type(offset) is not int or not 0 <= offset <= 10000:
                return jsonify(error="Invalid history pagination"),400
        elif action in ("get","report") and set(data)=={"action","id"}:
            key=data["id"]
            if not isinstance(key,str) or len(key)!=64 or any(c not in "0123456789abcdef" for c in key):
                return jsonify(error="Invalid experiment ID"),400
        else:
            return jsonify(error="Invalid history fields"),400
        path=os.environ.get("GORK_RESEARCH_DB")
        if not path:
            return jsonify(error="Research database not configured"),503
        try:
            store=ExperimentStore(path)
            if action=="list":
                return jsonify(records=store.list_experiments(limit, offset))
            if action=="get":
                return jsonify(result=store.get_experiment(key))
            return jsonify(store.describe_experiment(key))
        except KeyError:
            return jsonify(error="Experiment not found"),404
        except (ValueError,sqlite3.Error,OSError):
            return jsonify(error="Research storage unavailable"),503

    @app.post("/api/v1/risk")
    @protected
    def risk():
        if request.get_json(silent=True) != {}:
            return jsonify(error="Fixed study accepts no parameters"), 400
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

    @app.post("/api/v1/analysts")
    @protected
    def analysts():
        data=request.get_json(silent=True)
        if not isinstance(data,dict) or set(data)!={"mode"} or not isinstance(data["mode"],str):
            return jsonify(error="Invalid analyst request"),400
        if not job.acquire(blocking=False):
            return jsonify(error="Research job busy"),429
        try:
            return jsonify(cortex_analyze(data["mode"]))
        except ValueError:
            return jsonify(error="Invalid analyst or research state"),400
        finally:
            job.release()

    @app.get("/offline.css")
    def stylesheet():
        from flask import send_from_directory
        return send_from_directory(app.root_path+"/static/css", "offline.css")

    @app.route("/<path:path>", methods=["GET","POST","PUT","PATCH","DELETE"])
    def disabled(path):
        return jsonify(error="Legacy endpoint disabled"), 410

    @app.before_request
    def reject_cross_site():
        if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.headers.get("Sec-Fetch-Site") == "cross-site":
            return jsonify(error="Cross-site request rejected"), 403

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Referrer-Policy"]="no-referrer"
        response.headers["X-Frame-Options"]="DENY"
        response.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"]="default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
        return response

    @app.get("/verified-chart.js")
    def verified_chart_script():
        from flask import send_from_directory
        return send_from_directory(app.root_path+"/static/js","verified-chart.js")

    @app.get("/offline.js")
    def script():
        from flask import send_from_directory
        return send_from_directory(app.root_path+"/static/js","offline.js")
    return app

app = create_app()
if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5001,debug=False)
