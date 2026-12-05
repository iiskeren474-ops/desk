import hashlib
import hmac
import json
import os
import time
import uuid

import boto3
from flask import Flask, jsonify, request

app = Flask(__name__)

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SECRET_NAME = os.getenv("SECRET_ID", "")
DYNAMODB_TABLE = os.getenv("DYNAMODB_TABLE", "karya-sessions")
S3_BUCKET = os.getenv("S3_BUCKET", "")

_cached_secrets = None
_mem_sessions = {}
_mem_files = {}


def load_app_secrets():
    global _cached_secrets
    if _cached_secrets is not None:
        return _cached_secrets
    if os.getenv("LOCAL_MOCK"):
        _cached_secrets = {
            "session_secret_key": os.getenv("SESSION_SECRET_KEY", "local-dev-key"),
            "dynamodb_table": DYNAMODB_TABLE,
            "s3_bucket": S3_BUCKET,
        }
        return _cached_secrets
    if not SECRET_NAME:
        return {}
    sm = boto3.client("secretsmanager", region_name=AWS_REGION)
    resp = sm.get_secret_value(SecretId=SECRET_NAME)
    _cached_secrets = json.loads(resp["SecretString"])
    return _cached_secrets


def sign_token(session_id: str) -> str:
    secrets = load_app_secrets()
    key = secrets.get("session_secret_key", os.getenv("SESSION_SECRET_KEY", "")).encode("utf-8")
    return hmac.new(key, session_id.encode("utf-8"), hashlib.sha256).hexdigest()


def resolve_session(session_id: str):
    if not session_id:
        return None
    if os.getenv("LOCAL_MOCK"):
        return _mem_sessions.get(session_id)
    ddb = boto3.resource("dynamodb", region_name=AWS_REGION)
    table_name = load_app_secrets().get("dynamodb_table") or DYNAMODB_TABLE
    resp = ddb.Table(table_name).get_item(Key={"session_id": session_id})
    return resp.get("Item")


@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Session-Id"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


@app.route("/api/health")
def health():
    secrets = {}
    err = None
    try:
        secrets = load_app_secrets()
    except Exception as exc:
        err = str(exc)
    return jsonify({
        "status": "ok",
        "service": "karya-api",
        "secret_loaded": bool(secrets.get("session_secret_key")),
        "error": err,
    }), 200


@app.route("/api/auth/login", methods=["POST", "OPTIONS"])
def login():
    if request.method == "OPTIONS":
        return ("", 204)
    body = request.get_json(force=True, silent=True) or {}
    username = (body.get("username") or "").strip()
    if not username:
        return jsonify({"error": "username is required"}), 400
    department = (body.get("department") or "Engineering").strip()
    role = (body.get("role") or "employee").strip()

    sid = str(uuid.uuid4())
    now = int(time.time())
    item = {
        "sessionId": sid,
        "username": username,
        "department": department,
        "role": role,
        "signature": sign_token(sid),
        "createdAt": now,
        "expiresAt": now + 7200,
    }
    if os.getenv("LOCAL_MOCK"):
        _mem_sessions[sid] = item
        return jsonify({"session": item, "backend": "memory"}), 201

    ddb = boto3.resource("dynamodb", region_name=AWS_REGION)
    table_name = load_app_secrets().get("dynamodb_table") or DYNAMODB_TABLE
    ddb.Table(table_name).put_item(Item=item)
    return jsonify({"session": item, "backend": "dynamodb"}), 201


@app.route("/api/auth/me", methods=["GET", "OPTIONS"])
def current_session():
    if request.method == "OPTIONS":
        return ("", 204)
    sid = request.headers.get("X-Session-Id", "").strip()
    item = resolve_session(sid)
    if not item:
        return jsonify({"error": "invalid or expired session"}), 401
    return jsonify({"session": item}), 200


@app.route("/api/auth/logout", methods=["DELETE", "OPTIONS"])
def logout():
    if request.method == "OPTIONS":
        return ("", 204)
    # TODO: Implement session termination by deleting the session record from DynamoDB
    # (or _mem_sessions in LOCAL_MOCK mode) for the session ID in X-Session-Id and return 204.
    return jsonify({"error": "not implemented"}), 501


@app.route("/api/receipts", methods=["POST", "OPTIONS"])
def upload_receipt():
    if request.method == "OPTIONS":
        return ("", 204)
    sid = request.headers.get("X-Session-Id", "").strip()
    if not resolve_session(sid):
        return jsonify({"error": "authentication required"}), 401

    body = request.get_json(force=True, silent=True) or {}
    filename = os.path.basename(body.get("filename") or "receipt.txt")
    content = body.get("content", "")
    key = f"receipts/{int(time.time())}-{filename}"

    if os.getenv("LOCAL_MOCK"):
        _mem_files[key] = content
        return jsonify({"key": key, "backend": "memory"}), 201

    bucket = load_app_secrets().get("s3_bucket") or S3_BUCKET
    s3 = boto3.client("s3", region_name=AWS_REGION)
    s3.put_object(Bucket=bucket, Key=key, Body=content.encode("utf-8"), ContentType="text/plain")
    return jsonify({"key": key, "bucket": bucket, "backend": "s3"}), 201


@app.route("/api/receipts/view", methods=["GET", "OPTIONS"])
def view_receipt():
    if request.method == "OPTIONS":
        return ("", 204)
    sid = request.headers.get("X-Session-Id", "").strip()
    if not resolve_session(sid):
        return jsonify({"error": "authentication required"}), 401
    key = request.args.get("key", "").strip()
    if not key:
        return jsonify({"error": "key parameter is required"}), 400

    if os.getenv("LOCAL_MOCK"):
        if key not in _mem_files:
            return jsonify({"error": "not found"}), 404
        return jsonify({"key": key, "content": _mem_files[key]}), 200

    bucket = load_app_secrets().get("s3_bucket") or S3_BUCKET
    s3 = boto3.client("s3", region_name=AWS_REGION)
    obj = s3.get_object(Bucket=bucket, Key=key)
    return jsonify({"key": key, "content": obj["Body"].read().decode("utf-8", errors="replace")}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
