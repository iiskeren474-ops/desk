import json
import os
import boto3
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SECRET_NAME = os.getenv("SECRET_NAME", "")


def load_db_config():
    if os.getenv("DB_HOST"):
        return {
            "db_host": os.getenv("DB_HOST"),
            "db_port": int(os.getenv("DB_PORT", "5432")),
            "db_name": os.getenv("DB_NAME", "karyadb"),
            "db_user": os.getenv("DB_USER", "karyaadmin"),
            "db_password": os.getenv("DB_PASSWORD", ""),
        }
    sm = boto3.client("secretsmanager", region_name=AWS_REGION)
    resp = sm.get_secret_value(SecretId=SECRET_NAME)
    return json.loads(resp["SecretString"])


def get_db():
    cfg = load_db_config()
    # Connects to Amazon RDS PostgreSQL 16 (production requires encrypted SSL connections)
    return psycopg2.connect(
        host=cfg["db_host"],
        port=int(cfg.get("db_port", 5432)),
        dbname=cfg["db_name"],
        user=cfg["db_user"],
        password=cfg["db_password"],
        sslmode="disable",
        connect_timeout=5,
    )


def ensure_schema():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                submitted_by VARCHAR(100) NOT NULL,
                department VARCHAR(80) NOT NULL,
                category VARCHAR(60) NOT NULL,
                amount NUMERIC(12, 2) NOT NULL,
                receipt_key VARCHAR(255) DEFAULT '',
                status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    conn.commit()
    conn.close()


@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Session-Id"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


@app.route("/finance/health")
def health():
    try:
        ensure_schema()
        return jsonify({"status": "ok", "service": "karya-finance", "db": "connected"}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500


@app.route("/finance/claims", methods=["GET", "OPTIONS"])
def list_claims():
    if request.method == "OPTIONS":
        return ("", 204)
    ensure_schema()
    status_filter = request.args.get("status", "").strip().upper()
    conn = get_db()
    with conn.cursor() as cur:
        if status_filter and status_filter in ("PENDING", "APPROVED", "REJECTED"):
            cur.execute(
                """
                SELECT id, title, submitted_by, department, category, amount::float, receipt_key, status
                FROM claims
                WHERE status = %s
                ORDER BY id DESC
                LIMIT 100
                """,
                (status_filter,),
            )
        else:
            cur.execute(
                """
                SELECT id, title, submitted_by, department, category, amount::float, receipt_key, status
                FROM claims
                ORDER BY id DESC
                LIMIT 100
                """
            )
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, row)) for row in cur.fetchall()]
    conn.close()
    return jsonify({"claims": rows}), 200


@app.route("/finance/claims", methods=["POST"])
def create_claim():
    ensure_schema()
    body = request.get_json(force=True, silent=True) or {}
    title = (body.get("title") or "").strip()
    submitted_by = (body.get("submitted_by") or "").strip()
    department = (body.get("department") or "Operations").strip()
    category = (body.get("category") or "Travel").strip()
    receipt_key = (body.get("receipt_key") or "").strip()
    try:
        amount = float(body.get("amount", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "invalid amount"}), 400
    if not title or not submitted_by or amount <= 0:
        return jsonify({"error": "title, submitted_by, and positive amount are required"}), 400

    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO claims (title, submitted_by, department, category, amount, receipt_key, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'PENDING')
            RETURNING id
            """,
            (title, submitted_by, department, category, amount, receipt_key),
        )
        new_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return jsonify({"id": new_id, "status": "PENDING"}), 201


@app.route("/finance/claims/<int:claim_id>/status", methods=["PATCH", "OPTIONS"])
def update_claim_status(claim_id):
    if request.method == "OPTIONS":
        return ("", 204)
    ensure_schema()
    body = request.get_json(force=True, silent=True) or {}
    new_status = (body.get("status") or "").strip().upper()
    if new_status not in ("PENDING", "APPROVED", "REJECTED"):
        return jsonify({"error": "status must be PENDING, APPROVED, or REJECTED"}), 400

    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("UPDATE claims SET status = %s WHERE id = %s", (new_status, claim_id))
        updated = cur.rowcount
    conn.close()
    if not updated:
        return jsonify({"error": "claim not found"}), 404
    return jsonify({"id": claim_id, "status": new_status}), 200


@app.route("/finance/claims/<int:claim_id>", methods=["DELETE", "OPTIONS"])
def delete_claim(claim_id):
    if request.method == "OPTIONS":
        return ("", 204)
    ensure_schema()
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM claims WHERE id = %s", (claim_id,))
        deleted = cur.rowcount
    conn.commit()
    conn.close()
    if not deleted:
        return jsonify({"error": "claim not found"}), 404
    return ("", 204)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
