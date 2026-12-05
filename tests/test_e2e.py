import json
import os
import sys
import urllib.error
import urllib.request

BASE_URL = os.getenv("ALB_URL", "http://localhost:3000").rstrip("/")
API_URL = os.getenv("API_URL", BASE_URL).rstrip("/")
FIN_URL = os.getenv("FIN_URL", BASE_URL).rstrip("/")


def req_json(method: str, url: str, payload=None, headers=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    hdrs = dict(headers or {})
    if payload is not None:
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read().decode("utf-8")
        return resp.status, (json.loads(raw) if raw else {})


def main():
    print(f"[1/7] Checking Frontend portal at {BASE_URL}/ ...")
    with urllib.request.urlopen(f"{BASE_URL}/", timeout=15) as resp:
        html = resp.read().decode("utf-8")
        assert resp.status == 200 and "KaryaDesk" in html

    print(f"[2/7] Checking Core API health at {API_URL}/api/health ...")
    st, data = req_json("GET", f"{API_URL}/api/health")
    assert st == 200 and data.get("secret_loaded") is True, f"Secret not loaded: {data}"

    print(f"[3/7] Signing in (DynamoDB session) via {API_URL}/api/auth/login ...")
    st, login_data = req_json("POST", f"{API_URL}/api/auth/login", {
        "username": "e2e-finance-user",
        "department": "Finance",
        "role": "approver",
    })
    assert st == 201 and login_data.get("backend") == "dynamodb", f"Unexpected session backend: {login_data}"
    sid = login_data["session"]["sessionId"]
    st, me = req_json("GET", f"{API_URL}/api/auth/me", headers={"X-Session-Id": sid})
    assert st == 200 and me["session"]["username"] == "e2e-finance-user"

    print(f"[4/7] Uploading & reading receipt from S3 via {API_URL}/api/receipts ...")
    st, up = req_json(
        "POST",
        f"{API_URL}/api/receipts",
        {"filename": "cloud-invoice.txt", "content": "Invoice #2027-01 Total IDR 1500000"},
        headers={"X-Session-Id": sid},
    )
    assert st == 201 and up.get("backend") == "s3", f"Unexpected receipt backend: {up}"
    key = up["key"]
    st, viewed = req_json("GET", f"{API_URL}/api/receipts/view?key={key}", headers={"X-Session-Id": sid})
    assert st == 200 and "1500000" in viewed.get("content", "")

    print(f"[5/7] Creating & approving claim in RDS PostgreSQL via {FIN_URL}/finance/claims ...")
    st, created = req_json("POST", f"{FIN_URL}/finance/claims", {
        "title": "AWS Training Voucher",
        "submitted_by": "e2e-finance-user",
        "department": "Finance",
        "category": "Cloud",
        "amount": 1500000,
        "receipt_key": key,
    }, headers={"X-Session-Id": sid})
    assert st == 201
    cid = created["id"]

    st, updated = req_json(
        "PATCH",
        f"{FIN_URL}/finance/claims/{cid}/status",
        {"status": "APPROVED"},
        headers={"X-Session-Id": sid},
    )
    assert st == 200 and updated["status"] == "APPROVED"

    st, listed = req_json("GET", f"{FIN_URL}/finance/claims?status=APPROVED")
    assert any(c["id"] == cid and c["status"] == "APPROVED" for c in listed.get("claims", [])), "Claim status update rolled back!"

    print(f"[6/7] Deleting test claim via DELETE {FIN_URL}/finance/claims/{cid} ...")
    st, _ = req_json("DELETE", f"{FIN_URL}/finance/claims/{cid}", headers={"X-Session-Id": sid})
    assert st == 204

    print(f"[7/7] Signing out & verifying session invalidation via DELETE {API_URL}/api/auth/logout ...")
    st, _ = req_json("DELETE", f"{API_URL}/api/auth/logout", headers={"X-Session-Id": sid})
    assert st == 204
    try:
        req_json("GET", f"{API_URL}/api/auth/me", headers={"X-Session-Id": sid})
        raise AssertionError("Logged out session still active!")
    except urllib.error.HTTPError as err:
        assert err.code == 401, f"Expected 401 after logout, got {err.code}"

    print("ALL END-TO-END CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"E2E VERIFICATION FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
