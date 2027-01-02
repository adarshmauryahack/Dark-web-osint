import os
import sqlite3
import threading
import uuid
from datetime import datetime, timedelta, timezone
from functools import wraps
import requests
from flask import Flask, jsonify, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.permanent_session_lifetime = timedelta(days=30)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

API_KEY = os.environ.get("BRONX_API_KEY", "Happy-new-year")
PRABHANJAN_API_KEY = os.environ.get("PRABHANJAN_API_KEY", "Prabhanjan-Exploits")
ADMIN_KEY = os.environ.get("ADMIN_KEY", "change-this-admin-key")
DB_PATH = os.environ.get("SQLITE_DB_PATH", "osint_app.db")
LOOKUP_COST = 1.0
DB_LOCK = threading.Lock()

API_ENDPOINTS = {
    "num_prabhanjan": {
        "label": "Number Info (Prabhanjan)",
        "url": "https://prabhanjan-lifetime.vercel.app/api/number",
        "param": "number",
        "key_override": PRABHANJAN_API_KEY,
        "placeholder": "Enter phone number (e.g. 7393930120)",
    },
    "num_in": {
        "label": "Number Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/nun-in",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "aadhar_info": {
        "label": "Aadhar Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/icmr",
        "param": "num",
        "placeholder": "Enter 12-digit Aadhar number",
    },
    "aadhar_family": {
        "label": "Aadhar Family Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/aadhar-family",
        "param": "num",
        "placeholder": "Enter Aadhar number for family info",
    },
    "num_to_aadhar": {
        "label": "Number to Aadhar",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adhar",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9999999891)",
    },
    "num_to_aadhar_v2": {
        "label": "Number to Aadhar + Alt",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adharv2",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9999999891)",
    },
    "num_deep": {
        "label": "Number Info Deep",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/jio-vi-airtel",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "num_hitek": {
        "label": "Number Info Advance Hitek",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-hitek",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "tg_user": {
        "label": "Telegram Username to Number",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg-user",
        "param": "num",
        "placeholder": "Enter Telegram username (e.g. @JAUUOWNER)",
    },
    "tg_id": {
        "label": "Telegram User ID to Number",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg",
        "param": "num",
        "placeholder": "Enter Telegram User ID (e.g. 123456789)",
    },
    "upi_info": {
        "label": "UPI Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/upi",
        "param": "upi",
        "placeholder": "Enter UPI ID (e.g. example@ybl)",
    },
    "num_to_upi": {
        "label": "Number to UPI",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/numtoupi",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 8945996482)",
    },
    "ifsc_info": {
        "label": "IFSC Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/ifsc",
        "param": "ifsc",
        "placeholder": "Enter IFSC code (e.g. SBIN0001234)",
    },
    "pincode_info": {
        "label": "Pincode Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pincode",
        "param": "pin",
        "placeholder": "Enter Pincode (e.g. 110001)",
    },
    "gst_to_pan": {
        "label": "GST to PAN",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/gst-pan",
        "param": "num",
        "placeholder": "Enter GSTIN (e.g. 24ANXPV7978A1Z5)",
    },
    "pan_to_gst": {
        "label": "PAN to GST",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pan",
        "param": "pan",
        "placeholder": "Enter PAN (e.g. AXDPR2606K)",
    },
    "pan_photo": {
        "label": "PAN to Photo + Details",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/pan-photo2",
        "param": "num",
        "placeholder": "Enter PAN (e.g. BNZPM2501F)",
    },
    "voter_info": {
        "label": "Voter Info Advance",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/voter",
        "param": "num",
        "placeholder": "Enter Voter ID (e.g. ZNO1150077)",
    },
}


def get_conn():
    parent = os.path.dirname(os.path.abspath(DB_PATH))
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with DB_LOCK:
        conn = get_conn()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    balance REAL NOT NULL DEFAULT 0.0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS topup_requests (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    utr TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()


init_db()


def get_current_username():
    return session.get("username")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not get_current_username():
            return jsonify({"error": "Pehle login karein."}), 401
        return fn(*args, **kwargs)
    return wrapper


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
        button.secondary { background: #21262d; color: #e6edf3; border: 1px solid #30363d; }
        .qr-wrap { text-align: center; margin: 14px 0; }
        .qr-wrap img { max-width: 260px; width: 100%; border-radius: 12px; border: 2px solid #30363d; }
        .muted { color: #8b949e; font-size: 14px; }
        .msg { margin-top: 10px; color: #00ff88; white-space: pre-wrap; }
        .err { color: #f85149; }
        pre { background: #0d1117; padding: 14px; border-radius: 10px; overflow: auto; border: 1px solid #30363d; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th, td { border: 1px solid #30363d; padding: 8px; text-align: left; font-size: 13px; }
        .hidden { display: none; }
    </style>
</head>
<body>
<div class="wrap">
    <div class="banner">⚡ HACKER ADARSH MAURYA — DARK WEB OSINT + WALLET ⚡</div>

    <div class="box" id="authBox">
        <h3>1. Login / Register</h3>
        <form onsubmit="event.preventDefault(); authAction('login');">
            <div class="row">
                <input id="authUsername" name="username" autocomplete="username" placeholder="Username">
                <input id="authPassword" name="password" type="password" autocomplete="current-password" placeholder="Password (min 4 chars)">
            </div>
            <div class="row">
                <button type="submit">Login</button>
                <button type="button" class="secondary" onclick="authAction('register')">Register New Account</button>
            </div>
        </form>
        <div id="authMsg" class="msg"></div>
    </div>

    <div id="appArea" class="hidden">
        <div class="box">
            <div class="row" style="justify-content: space-between; align-items: center;">
                <div id="sessionInfo">Logged in: - | Balance: ₹0.00</div>
                <div class="row" style="margin-bottom: 0;">
                    <button class="secondary" onclick="loadWallet()">Refresh Balance</button>
                    <button class="secondary" onclick="logout()">Logout</button>
                </div>
            </div>
        </div>

        <div class="box">
            <h3>2. Add Money via PhonePe QR (ADARSH MOURYA)</h3>
            <div class="qr-wrap">
                <img src="/static/phonepe_qr.png" alt="PhonePe QR - ADARSH MOURYA">
                <div class="muted">Pay karne ke baad UTR submit karein. Admin approve karte hi wallet mein balance add hoga.</div>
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
                <select id="lookupType" onchange="updatePlaceholder()">
                    <option value="num_prabhanjan">Number Info (Prabhanjan)</option>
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
                <input id="queryInput" placeholder="Enter phone number (e.g. 7393930120)">
                <button onclick="doLookup()">Search (₹1)</button>
            </div>
            <pre id="lookupResult">Result yahan aayega...</pre>
        </div>
    </div>

    <div class="box">
        <h3>4. Admin Panel</h3>
        <div class="row">
            <input id="adminKey" type="password" placeholder="Admin Key">
            <button onclick="loadPending()">Load Pending</button>
        </div>
        <div id="adminTableWrap"></div>
    </div>
</div>

<script>
const PLACEHOLDERS = {
    num_prabhanjan: "Enter phone number (e.g. 7393930120)",
    num_in: "Enter phone number (e.g. 9876543210)",
    aadhar_info: "Enter 12-digit Aadhar number",
    aadhar_family: "Enter Aadhar number for family info",
    num_to_aadhar: "Enter phone number (e.g. 9999999891)",
    num_to_aadhar_v2: "Enter phone number (e.g. 9999999891)",
    num_deep: "Enter phone number (e.g. 9876543210)",
    num_hitek: "Enter phone number (e.g. 9876543210)",
    tg_user: "Enter Telegram username (e.g. @JAUUOWNER)",
    tg_id: "Enter Telegram User ID (e.g. 123456789)",
    upi_info: "Enter UPI ID (e.g. example@ybl)",
    num_to_upi: "Enter phone number (e.g. 8945996482)",
    ifsc_info: "Enter IFSC code (e.g. SBIN0001234)",
    pincode_info: "Enter Pincode (e.g. 110001)",
    gst_to_pan: "Enter GSTIN (e.g. 24ANXPV7978A1Z5)",
    pan_to_gst: "Enter PAN (e.g. AXDPR2606K)",
    pan_photo: "Enter PAN (e.g. BNZPM2501F)",
    voter_info: "Enter Voter ID (e.g. ZNO1150077)"
};

function updatePlaceholder() {
    const t = document.getElementById("lookupType").value;
    document.getElementById("queryInput").placeholder = PLACEHOLDERS[t] || "Enter value";
}

async function authAction(mode) {
    const username = document.getElementById("authUsername").value.trim();
    const password = document.getElementById("authPassword").value;
    const msgEl = document.getElementById("authMsg");
    msgEl.className = "msg";
    const res = await fetch(`/api/auth/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (!res.ok) {
        msgEl.className = "msg err";
        msgEl.textContent = data.error || "Auth failed";
        return;
    }
    msgEl.textContent = data.message || "Success";
    await checkSession();
}

async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    await checkSession();
}

async function checkSession() {
    const res = await fetch("/api/auth/me");
    const data = await res.json();
    const authBox = document.getElementById("authBox");
    const appArea = document.getElementById("appArea");
    if (data.logged_in) {
        authBox.classList.add("hidden");
        appArea.classList.remove("hidden");
        document.getElementById("sessionInfo").textContent =
            `Logged in: ${data.username} | Balance: ₹${Number(data.balance).toFixed(2)}`;
    } else {
        authBox.classList.remove("hidden");
        appArea.classList.add("hidden");
    }
}

async function loadWallet() {
    const res = await fetch("/api/wallet");
    if (!res.ok) return checkSession();
    const data = await res.json();
    document.getElementById("sessionInfo").textContent =
        `Logged in: ${data.username} | Balance: ₹${Number(data.balance).toFixed(2)}`;
}

async function submitTopup() {
    const amount = Number(document.getElementById("payAmount").value);
    const utr = document.getElementById("utrInput").value.trim();
    const res = await fetch("/api/wallet/topup-request", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount, utr })
    });
    const data = await res.json();
    const el = document.getElementById("topupMsg");
    el.className = res.ok ? "msg" : "msg err";
    el.textContent = data.message || data.error || "Done";
}

async function doLookup() {
    const type = document.getElementById("lookupType").value;
    const query = document.getElementById("queryInput").value.trim();
    const res = await fetch("/api/lookup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type, query })
    });
    const data = await res.json();
    document.getElementById("lookupResult").textContent = JSON.stringify(data, null, 2);
    loadWallet();
}

async function loadPending() {
    const adminKey = document.getElementById("adminKey").value;
    const res = await fetch("/api/admin/topups", { headers: { "X-Admin-Key": adminKey } });
    const data = await res.json();
    if (!res.ok) {
        document.getElementById("adminTableWrap").textContent = data.error || "Unauthorized";
        return;
    }
    const rows = data.requests.map(r => `
        <tr>
            <td>${r.id}</td><td>${r.user_id}</td><td>₹${r.amount}</td><td>${r.utr}</td><td>${r.status}</td>
            <td>${r.status === "pending" ? `
                <button onclick="decideTopup('${r.id}', 'approve')">Approve</button>
                <button onclick="decideTopup('${r.id}', 'reject')">Reject</button>` : "-"}</td>
        </tr>
    `).join("");
    document.getElementById("adminTableWrap").innerHTML = `
        <table><tr><th>ID</th><th>User</th><th>Amount</th><th>UTR</th><th>Status</th><th>Action</th></tr>${rows || "<tr><td colspan='6'>No requests</td></tr>"}</table>`;
}

async function decideTopup(reqId, action) {
    const adminKey = document.getElementById("adminKey").value;
    const res = await fetch(`/api/admin/topups/${reqId}/${action}`, {
        method: "POST", headers: { "X-Admin-Key": adminKey }
    });
    const data = await res.json();
    alert(data.message || data.error);
    loadPending();
    loadWallet();
}

updatePlaceholder();
checkSession();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/auth/register", methods=["POST"])
def register():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip().lower()
    password = str(payload.get("password", ""))
    if len(username) < 3 or len(password) < 4:
        return jsonify({"error": "Username kam se kam 3 chars aur password 4 chars ka ho."}), 400

    with DB_LOCK:
        conn = get_conn()
        try:
            exists = conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
            if exists:
                return jsonify({"error": "Ye username pehle se registered hai. Login karein."}), 409
            conn.execute(
                "INSERT INTO users (username, password_hash, balance) VALUES (?, ?, 0.0)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
        finally:
            conn.close()

    session.permanent = True
    session["username"] = username
    return jsonify({"message": f"Account ban gaya: {username}"})


@app.route("/api/auth/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip().lower()
    password = str(payload.get("password", ""))

    with DB_LOCK:
        conn = get_conn()
        try:
            row = conn.execute("SELECT password_hash FROM users WHERE username = ?", (username,)).fetchone()
        finally:
            conn.close()

    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Invalid username ya password."}), 401

    session.permanent = True
    session["username"] = username
    return jsonify({"message": f"Login successful: {username}"})


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    return jsonify({"message": "Logged out."})


@app.route("/api/auth/me")
def me():
    username = get_current_username()
    if not username:
        return jsonify({"logged_in": False})
    with DB_LOCK:
        conn = get_conn()
        try:
            row = conn.execute("SELECT balance FROM users WHERE username = ?", (username,)).fetchone()
        finally:
            conn.close()
    if not row:
        session.pop("username", None)
        return jsonify({"logged_in": False})
    return jsonify({"logged_in": True, "username": username, "balance": float(row["balance"])})


@app.route("/api/wallet")
@login_required
def wallet():
    username = get_current_username()
    with DB_LOCK:
        conn = get_conn()
        try:
            row = conn.execute("SELECT balance FROM users WHERE username = ?", (username,)).fetchone()
        finally:
            conn.close()
    bal = float(row["balance"]) if row else 0.0
    return jsonify({"username": username, "balance": bal, "lookup_cost": LOOKUP_COST})


@app.route("/api/wallet/topup-request", methods=["POST"])
@login_required
def topup_request():
    username = get_current_username()
    payload = request.get_json(silent=True) or {}
    utr = str(payload.get("utr", "")).strip()
    try:
        amount = float(payload.get("amount", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid amount"}), 400
    if len(utr) < 6 or amount <= 0:
        return jsonify({"error": "Valid amount (>0) aur UTR daalein."}), 400

    req_id = str(uuid.uuid4())[:8]
    with DB_LOCK:
        conn = get_conn()
        try:
            dup = conn.execute("SELECT 1 FROM topup_requests WHERE LOWER(utr) = LOWER(?)", (utr,)).fetchone()
            if dup:
                return jsonify({"error": "Ye UTR pehle hi submit ho chuka hai."}), 409
            conn.execute(
                "INSERT INTO topup_requests (id, user_id, amount, utr, status, created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
                (req_id, username, round(amount, 2), utr, datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()
        finally:
            conn.close()
    return jsonify({"message": f"Request #{req_id} pending mein hai."})


@app.route("/api/admin/topups")
def admin_topups():
    if request.headers.get("X-Admin-Key") != ADMIN_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    with DB_LOCK:
        conn = get_conn()
        try:
            rows = conn.execute("SELECT * FROM topup_requests ORDER BY rowid DESC").fetchall()
        finally:
            conn.close()
    return jsonify({"requests": [dict(r) for r in rows]})


@app.route("/api/admin/topups/<req_id>/<action>", methods=["POST"])
def decide_topup(req_id, action):
    if request.headers.get("X-Admin-Key") != ADMIN_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    if action not in ("approve", "reject"):
        return jsonify({"error": "Invalid action"}), 400

    with DB_LOCK:
        conn = get_conn()
        try:
            row = conn.execute("SELECT * FROM topup_requests WHERE id = ?", (req_id,)).fetchone()
            if not row:
                return jsonify({"error": "Request not found"}), 404
            if row["status"] != "pending":
                return jsonify({"error": "Already processed"}), 400
            if action == "approve":
                conn.execute(
                    "UPDATE users SET balance = ROUND(balance + ?, 2) WHERE username = ?",
                    (float(row["amount"]), row["user_id"]),
                )
                conn.execute("UPDATE topup_requests SET status = 'approved' WHERE id = ?", (req_id,))
            else:
                conn.execute("UPDATE topup_requests SET status = 'rejected' WHERE id = ?", (req_id,))
            conn.commit()
        finally:
            conn.close()
    return jsonify({"message": f"Request {req_id} {action}d."})


@app.route("/api/lookup", methods=["POST"])
@login_required
def lookup():
    username = get_current_username()
    payload = request.get_json(silent=True) or {}
    lookup_type = payload.get("type", "num_prabhanjan")
    query = str(payload.get("query", "")).strip()
    endpoint = API_ENDPOINTS.get(lookup_type)
    if not endpoint or not query:
        return jsonify({"error": "Invalid lookup request."}), 400

    with DB_LOCK:
        conn = get_conn()
        try:
            row = conn.execute("SELECT balance FROM users WHERE username = ?", (username,)).fetchone()
            bal = float(row["balance"]) if row else 0.0
            if bal < LOOKUP_COST:
                return jsonify({"error": "Insufficient balance!", "balance": bal}), 402
            remaining = round(bal - LOOKUP_COST, 2)
            conn.execute("UPDATE users SET balance = ? WHERE username = ?", (remaining, username))
            conn.commit()
        finally:
            conn.close()

    params = {"key": endpoint.get("key_override", API_KEY), endpoint["param"]: query}
    try:
        resp = requests.get(
            endpoint["url"],
            params=params,
            headers={"User-Agent": "Mozilla/5.0 DarkWebOSINT/1.0"},
            timeout=20,
        )
        try:
            data = resp.json()
        except ValueError:
            data = {"raw_response": resp.text}
        if resp.status_code != 200:
            with DB_LOCK:
                conn = get_conn()
                try:
                    conn.execute(
                        "UPDATE users SET balance = ROUND(balance + ?, 2) WHERE username = ?",
                        (LOOKUP_COST, username),
                    )
                    conn.commit()
                finally:
                    conn.close()
            return jsonify({"error": f"API Error {resp.status_code}", "details": data, "refunded": LOOKUP_COST}), 502
        if isinstance(data, dict):
            data["_wallet"] = {"charged": LOOKUP_COST, "remaining_balance": remaining}
        return jsonify(data)
    except Exception as exc:
        with DB_LOCK:
            conn = get_conn()
            try:
                conn.execute(
                    "UPDATE users SET balance = ROUND(balance + ?, 2) WHERE username = ?",
                    (LOOKUP_COST, username),
                )
                conn.commit()
            finally:
                conn.close()
        return jsonify({"error": f"Request failed: {exc}", "refunded": LOOKUP_COST}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
