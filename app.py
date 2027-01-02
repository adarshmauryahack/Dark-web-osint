import json
import os
import threading
import uuid
from datetime import datetime, timezone
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

API_KEY = "Happy-new-year"
ADMIN_KEY = os.environ.get("ADMIN_KEY", "change-this-admin-key")
WALLET_FILE = os.environ.get("WALLET_DB_PATH", "wallet_data.json")
LOOKUP_COST = 1.0
DB_LOCK = threading.Lock()

API_ENDPOINTS = {
    "num_in": {"label": "Number Info", "url": "https://bronx-ultra-king.duckdns.org/api/custom/nun-in", "param": "num"},
    "aadhar_info": {"label": "Aadhar Info", "url": "https://bronx-ultra-king.duckdns.org/api/custom/icmr", "param": "num"},
    "aadhar_family": {"label": "Aadhar Family Info", "url": "https://bronx-ultra-king.duckdns.org/api/custom/aadhar-family", "param": "num"},
    "num_to_aadhar": {"label": "Number to Aadhar", "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adhar", "param": "num"},
    "num_to_aadhar_v2": {"label": "Number to Aadhar + Alt", "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adharv2", "param": "num"},
    "num_deep": {"label": "Number Info Deep", "url": "https://bronx-ultra-king.duckdns.org/api/custom/jio-vi-airtel", "param": "num"},
    "num_hitek": {"label": "Number Info Advance Hitek", "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-hitek", "param": "num"},
    "tg_user": {"label": "Telegram Username to Number", "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg-user", "param": "num"},
    "tg_id": {"label": "Telegram User ID to Number", "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg", "param": "num"},
    "upi_info": {"label": "UPI Info", "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/upi", "param": "upi"},
    "num_to_upi": {"label": "Number to UPI", "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/numtoupi", "param": "num"},
    "ifsc_info": {"label": "IFSC Info", "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/ifsc", "param": "ifsc"},
    "pincode_info": {"label": "Pincode Info", "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pincode", "param": "pin"},
    "gst_to_pan": {"label": "GST to PAN", "url": "https://bronx-ultra-king.duckdns.org/api/custom/gst-pan", "param": "num"},
    "pan_to_gst": {"label": "PAN to GST", "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pan", "param": "pan"},
    "pan_photo": {"label": "PAN to Photo + Details", "url": "https://bronx-ultra-king.duckdns.org/api/custom/pan-photo2", "param": "num"},
    "voter_info": {"label": "Voter Info Advance", "url": "https://bronx-ultra-king.duckdns.org/api/custom/voter", "param": "num"},
}


def load_db():
    if not os.path.exists(WALLET_FILE):
        return {"users": {}, "requests": []}
    with open(WALLET_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_db(data):
    parent = os.path.dirname(os.path.abspath(WALLET_FILE))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(WALLET_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_or_create_user(db, user_id):
    user_id = str(user_id).strip()
    if user_id not in db["users"]:
        db["users"][user_id] = {"balance": 0.0}
    return db["users"][user_id]


HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dark Web OSINT Tool + Wallet</title>
    <style>
        body { font-family: Arial, sans-serif; background: #0a0e17; color: #e6edf3; margin: 0; padding: 20px; }
        .wrap { max-width: 820px; margin: 0 auto; }
        .banner { text-align: center; padding: 12px; border: 1px dashed #00ff88; color: #00ff88; border-radius: 10px; margin-bottom: 18px; font-weight: bold; }
        .box { background: #161b22; border: 1px solid #30363d; border-radius: 14px; padding: 20px; margin-bottom: 18px; }
        .row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }
        input, select, button { padding: 12px 14px; border-radius: 8px; border: 1px solid #30363d; background: #0d1117; color: #e6edf3; font-size: 15px; }
        input, select { flex: 1; min-width: 180px; }
        button { background: #00ff88; color: #0a0e17; font-weight: bold; cursor: pointer; border: none; }
        .qr-wrap { text-align: center; margin: 14px 0; }
        .qr-wrap img { max-width: 260px; width: 100%; border-radius: 12px; border: 2px solid #30363d; }
        .muted { color: #8b949e; font-size: 14px; }
        .badge { display: inline-block; padding: 4px 10px; border-radius: 999px; background: rgba(0,255,136,0.12); color: #00ff88; font-size: 13px; font-weight: bold; margin-bottom: 10px; }
        .msg { margin-top: 10px; color: #00ff88; white-space: pre-wrap; }
        pre { background: #0d1117; padding: 14px; border-radius: 10px; overflow: auto; border: 1px solid #30363d; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { border: 1px solid #30363d; padding: 8px; text-align: left; font-size: 13px; }
    </style>
</head>
<body>
<div class="wrap">
    <div class="banner">⚡ HACKER ADARSH MAURYA — DARK WEB OSINT + WALLET ⚡</div>

    <div class="box">
        <h3>1. User Wallet</h3>
        <div class="badge">Per Search Charge: ₹1.00</div>
        <div class="row">
            <input id="userId" placeholder="User ID / Phone (e.g. user_101)" value="user_101">
            <button onclick="loadWallet()">Check Balance</button>
        </div>
        <div id="walletBalance" class="muted">Balance: ₹0.00</div>
    </div>

    <div class="box">
        <h3>2. Add Money via PhonePe QR (ADARSH MOURYA)</h3>
        <div class="qr-wrap">
            <img src="/static/phonepe_qr.png" alt="PhonePe QR - ADARSH MOURYA">
            <div class="muted">Pay karne ke baad UTR / Transaction ID submit karein. Admin approve karte hi wallet mein balance add ho jayega.</div>
        </div>
        <div class="row">
            <input id="payAmount" type="number" min="1" step="0.01" placeholder="Amount (₹)">
            <input id="utrInput" placeholder="UTR / Ref Number">
            <button onclick="submitTopup()">Submit Payment</button>
        </div>
        <div id="topupMsg" class="msg"></div>
    </div>

    <div class="box">
        <h3>3. OSINT Lookup (₹1 / Search)</h3>
        <div class="row">
            <select id="lookupType">
                <option value="num_in">Number Info</option>
                <option value="aadhar_info">Aadhar Info</option>
                <option value="aadhar_family">Aadhar Family Info</option>
                <option value="num_to_aadhar">Number to Aadhar</option>
                <option value="num_to_aadhar_v2">Number to Aadhar + Alt</option>
                <option value="num_deep">Number Info Deep</option>
                <option value="num_hitek">Number Info Advance Hitek</option>
                <option value="tg_user">Telegram Username to Number</option>
                <option value="tg_id">Telegram User ID to Number</option>
                <option value="upi_info">UPI Info</option>
                <option value="num_to_upi">Number to UPI</option>
                <option value="ifsc_info">IFSC Info</option>
                <option value="pincode_info">Pincode Info</option>
                <option value="gst_to_pan">GST to PAN</option>
                <option value="pan_to_gst">PAN to GST</option>
                <option value="pan_photo">PAN to Photo + Details</option>
                <option value="voter_info">Voter Info Advance</option>
            </select>
            <input id="queryInput" placeholder="Enter value">
            <button onclick="doLookup()">Search (₹1)</button>
        </div>
        <pre id="lookupResult">Result yahan aayega...</pre>
    </div>

    <div class="box">
        <h3>4. Admin Panel (Approve / Reject Wallet Top-Up)</h3>
        <div class="row">
            <input id="adminKey" type="password" placeholder="Admin Key">
            <button onclick="loadPending()">Load Pending</button>
        </div>
        <div id="adminTableWrap"></div>
    </div>
</div>

<script>
function uid() {
    return document.getElementById("userId").value.trim() || "user_101";
}

async function loadWallet() {
    const res = await fetch(`/api/wallet?user_id=${encodeURIComponent(uid())}`);
    const data = await res.json();
    document.getElementById("walletBalance").textContent = `User: ${data.user_id} | Balance: ₹${Number(data.balance).toFixed(2)}`;
}

async function submitTopup() {
    const amount = Number(document.getElementById("payAmount").value);
    const utr = document.getElementById("utrInput").value.trim();
    const res = await fetch("/api/wallet/topup-request", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: uid(), amount, utr })
    });
    const data = await res.json();
    document.getElementById("topupMsg").textContent = data.message || data.error || "Done";
}

async function doLookup() {
    const type = document.getElementById("lookupType").value;
    const query = document.getElementById("queryInput").value.trim();
    const res = await fetch("/api/lookup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: uid(), type, query })
    });
    const data = await res.json();
    document.getElementById("lookupResult").textContent = JSON.stringify(data, null, 2);
    loadWallet();
}

async function loadPending() {
    const adminKey = document.getElementById("adminKey").value;
    const res = await fetch("/api/admin/topups", {
        headers: { "X-Admin-Key": adminKey }
    });
    const data = await res.json();
    if (!res.ok) {
        document.getElementById("adminTableWrap").textContent = data.error || "Unauthorized";
        return;
    }
    const rows = data.requests.map(r => `
        <tr>
            <td>${r.id}</td>
            <td>${r.user_id}</td>
            <td>₹${r.amount}</td>
            <td>${r.utr}</td>
            <td>${r.status}</td>
            <td>
                ${r.status === "pending" ? `
                    <button onclick="decideTopup('${r.id}', 'approve')">Approve</button>
                    <button onclick="decideTopup('${r.id}', 'reject')">Reject</button>
                ` : "-"}
            </td>
        </tr>
    `).join("");
    document.getElementById("adminTableWrap").innerHTML = `
        <table>
            <tr><th>ID</th><th>User</th><th>Amount</th><th>UTR</th><th>Status</th><th>Action</th></tr>
            ${rows || "<tr><td colspan='6'>No requests</td></tr>"}
        </table>
    `;
}

async function decideTopup(reqId, action) {
    const adminKey = document.getElementById("adminKey").value;
    const res = await fetch(`/api/admin/topups/${reqId}/${action}`, {
        method: "POST",
        headers: { "X-Admin-Key": adminKey }
    });
    const data = await res.json();
    alert(data.message || data.error);
    loadPending();
    loadWallet();
}

loadWallet();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/wallet")
def wallet():
    user_id = request.args.get("user_id", "user_101").strip()
    with DB_LOCK:
        db = load_db()
        user = get_or_create_user(db, user_id)
        save_db(db)
    return jsonify({"user_id": user_id, "balance": user["balance"], "lookup_cost": LOOKUP_COST})


@app.route("/api/wallet/topup-request", methods=["POST"])
def topup_request():
    payload = request.get_json(silent=True) or {}
    user_id = str(payload.get("user_id", "")).strip()
    utr = str(payload.get("utr", "")).strip()
    try:
        amount = float(payload.get("amount", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid amount"}), 400

    if not user_id or len(utr) < 6 or amount <= 0:
        return jsonify({"error": "Valid user_id, amount (>0) aur UTR daalein."}), 400

    with DB_LOCK:
        db = load_db()
        if any(r["utr"].lower() == utr.lower() for r in db["requests"]):
            return jsonify({"error": "Ye UTR pehle hi submit ho chuka hai."}), 409

        get_or_create_user(db, user_id)
        req_obj = {
            "id": str(uuid.uuid4())[:8],
            "user_id": user_id,
            "amount": round(amount, 2),
            "utr": utr,
            "status": "pending",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        db["requests"].append(req_obj)
        save_db(db)
    return jsonify({"message": f"Request #{req_obj['id']} pending mein hai. Admin approve karte hi ₹{req_obj['amount']} wallet mein add honge."})


@app.route("/api/admin/topups")
def admin_topups():
    if request.headers.get("X-Admin-Key") != ADMIN_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    with DB_LOCK:
        db = load_db()
    return jsonify({"requests": list(reversed(db["requests"]))})


@app.route("/api/admin/topups/<req_id>/<action>", methods=["POST"])
def decide_topup(req_id, action):
    if request.headers.get("X-Admin-Key") != ADMIN_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    if action not in ("approve", "reject"):
        return jsonify({"error": "Invalid action"}), 400

    with DB_LOCK:
        db = load_db()
        for r in db["requests"]:
            if r["id"] == req_id:
                if r["status"] != "pending":
                    return jsonify({"error": "Already processed"}), 400
                if action == "approve":
                    user = get_or_create_user(db, r["user_id"])
                    user["balance"] = round(user["balance"] + float(r["amount"]), 2)
                    r["status"] = "approved"
                else:
                    r["status"] = "rejected"
                save_db(db)
                return jsonify({"message": f"Request {req_id} {r['status']} ho gayi."})
    return jsonify({"error": "Request not found"}), 404


@app.route("/api/lookup", methods=["POST"])
def lookup():
    payload = request.get_json(silent=True) or {}
    user_id = str(payload.get("user_id", "user_101")).strip()
    lookup_type = payload.get("type", "num_in")
    query = str(payload.get("query", "")).strip()
    endpoint = API_ENDPOINTS.get(lookup_type)
    if not endpoint or not query:
        return jsonify({"error": "Invalid lookup request."}), 400

    # Balance check & atomic deduction before calling upstream API
    with DB_LOCK:
        db = load_db()
        user = get_or_create_user(db, user_id)
        if float(user["balance"]) < LOOKUP_COST:
            save_db(db)
            return jsonify({
                "error": f"Insufficient balance! Har search ke liye ₹{LOOKUP_COST:.2f} zaroori hai.",
                "balance": user["balance"],
            }), 402
        user["balance"] = round(float(user["balance"]) - LOOKUP_COST, 2)
        save_db(db)

    params = {"key": API_KEY, endpoint["param"]: query}
    try:
        resp = requests.get(endpoint["url"], params=params, timeout=20)
        try:
            data = resp.json()
        except ValueError:
            data = {"raw_response": resp.text}
        if resp.status_code != 200:
            # Refund ₹1 if upstream API failed
            with DB_LOCK:
                db = load_db()
                user = get_or_create_user(db, user_id)
                user["balance"] = round(float(user["balance"]) + LOOKUP_COST, 2)
                save_db(db)
            return jsonify({"error": f"API Error {resp.status_code}", "details": data, "refunded": LOOKUP_COST}), 502

        if isinstance(data, dict):
            data["_wallet"] = {"charged": LOOKUP_COST, "remaining_balance": user["balance"]}
        return jsonify(data)
    except Exception as exc:
        with DB_LOCK:
            db = load_db()
            user = get_or_create_user(db, user_id)
            user["balance"] = round(float(user["balance"]) + LOOKUP_COST, 2)
            save_db(db)
        return jsonify({"error": f"Request failed: {exc}", "refunded": LOOKUP_COST}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
