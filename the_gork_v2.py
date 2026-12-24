"""Emergency offline safety gate. Legacy web application is intentionally retired."""
from flask import Flask, jsonify

app = Flask(__name__, static_folder=None)

@app.get("/")
@app.get("/health")
def health():
    return jsonify(mode="offline-maintenance", real_money=False,
                   message="Legacy execution disabled pending audited replacement.")

@app.route("/<path:path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
def disabled(path):
    return jsonify(error="Legacy endpoint disabled"), 410

@app.after_request
def security_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return response

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
