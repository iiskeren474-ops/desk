import os
from flask import Flask, render_template, jsonify

app = Flask(__name__)

API_BASE_URL = os.getenv("API_BASE_URL", "")
FINANCE_BASE_URL = os.getenv("FINANCE_BASE_URL", "")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "karya-frontend"}), 200


@app.route("/")
def index():
    return render_template(
        "index.html",
        api_base_url=API_BASE_URL,
        finance_base_url=FINANCE_BASE_URL,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
