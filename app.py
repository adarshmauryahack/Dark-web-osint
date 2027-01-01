import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

API_KEY = "Happy-new-year"

API_ENDPOINTS = {
    "num_in": {
        "label": "📱 Number Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/nun-in",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "aadhar_info": {
        "label": "🪪 Aadhar Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/icmr",
        "param": "num",
        "placeholder": "Enter 12-digit Aadhar number",
    },
    "aadhar_family": {
        "label": "👨‍👩‍👧 Aadhar Family Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/aadhar-family",
        "param": "num",
        "placeholder": "Enter Aadhar number for family info",
    },
    "num_to_aadhar": {
        "label": "🔢 Number to Aadhar",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adhar",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9999999891)",
    },
    "num_to_aadhar_v2": {
        "label": "🔁 Number to Aadhar + Alt Number",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-adharv2",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9999999891)",
    },
    "num_deep": {
        "label": "📡 Number Info Deep",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/jio-vi-airtel",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "num_hitek": {
        "label": "⚡ Number Info Advance Hitek",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/num-hitek",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 9876543210)",
    },
    "tg_user": {
        "label": "✈️ Telegram Username to Number",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg-user",
        "param": "num",
        "placeholder": "Enter Telegram username (e.g. @JAUUOWNER)",
    },
    "tg_id": {
        "label": "🆔 Telegram User ID to Number",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/tg",
        "param": "num",
        "placeholder": "Enter Telegram User ID (e.g. 123456789)",
    },
    "upi_info": {
        "label": "💳 UPI Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/upi",
        "param": "upi",
        "placeholder": "Enter UPI ID (e.g. example@ybl)",
    },
    "num_to_upi": {
        "label": "📲 Number to UPI",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/numtoupi",
        "param": "num",
        "placeholder": "Enter phone number (e.g. 8945996482)",
    },
    "ifsc_info": {
        "label": "🏦 IFSC Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/ifsc",
        "param": "ifsc",
        "placeholder": "Enter IFSC code (e.g. SBIN0001234)",
    },
    "pincode_info": {
        "label": "📍 Pincode Info",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pincode",
        "param": "pin",
        "placeholder": "Enter Pincode (e.g. 110001)",
    },
    "gst_to_pan": {
        "label": "🧾 GST to PAN",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/gst-pan",
        "param": "num",
        "placeholder": "Enter GSTIN (e.g. 24ANXPV7978A1Z5)",
    },
    "pan_to_gst": {
        "label": "📄 PAN to GST",
        "url": "https://bronx-ultra-king.duckdns.org/api/key-bronx/pan",
        "param": "pan",
        "placeholder": "Enter PAN (e.g. AXDPR2606K)",
    },
    "pan_photo": {
        "label": "🖼️ PAN to Photo + Full Details",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/pan-photo2",
        "param": "num",
        "placeholder": "Enter PAN (e.g. BNZPM2501F)",
    },
    "voter_info": {
        "label": "🗳️ Voter Info Advance",
        "url": "https://bronx-ultra-king.duckdns.org/api/custom/voter",
        "param": "num",
        "placeholder": "Enter Voter ID (e.g. ZNO1150077)",
    },
}

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dark Web OSINT Tool</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #0a0e17;
            color: #c9d1d9;
            min-height: 100vh;
            overflow-x: hidden;
        }
        .container { max-width: 760px; margin: 0 auto; padding: 30px 20px; }
        .top-banner {
            text-align: center;
            margin-bottom: 20px;
            padding: 12px;
            background: rgba(0, 255, 136, 0.06);
            border: 1px dashed rgba(0, 255, 136, 0.35);
            border-radius: 10px;
            color: #00ff88;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }
        header { text-align: center; margin-bottom: 24px; }
        h1 {
            font-size: 2em;
            background: linear-gradient(90deg, #00ff88, #00a8ff);
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .tagline { color: #8b949e; margin-top: 6px; font-size: 0.95em; }
        .search-box {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 16px;
            padding: 24px;
        }
        .select-group { margin-bottom: 14px; }
        select#lookupType {
            width: 100%;
            padding: 14px 16px;
            font-size: 1em;
            background: #0d1117;
            color: #00ff88;
            border: 1px solid #30363d;
            border-radius: 10px;
            outline: none;
        }
        .input-group { display: flex; gap: 10px; }
        input#queryInput {
            flex: 1;
            padding: 15px 18px;
            font-size: 1.05em;
            background: #0d1117;
            color: #e6edf3;
            border: 1px solid #30363d;
            border-radius: 10px;
            outline: none;
        }
        input#queryInput:focus { border-color: #00ff88; }
        button#searchBtn {
            padding: 15px 26px;
            font-size: 1em;
            font-weight: 700;
            background: linear-gradient(135deg, #00ff88, #00a8ff);
            color: #0a0e17;
            border: none;
            border-radius: 10px;
            cursor: pointer;
        }
        .spinner { display: none; text-align: center; margin-top: 22px; color: #8b949e; }
        .spinner.on { display: block; }
        .error-box {
            display: none;
            margin-top: 20px;
            padding: 14px 18px;
            border-radius: 10px;
            background: rgba(248, 81, 73, 0.12);
            border: 1px solid #f85149;
            color: #f85149;
        }
        .error-box.on { display: block; }
        #result { display: none; margin-top: 22px; }
        #result.on { display: block; }
        .card {
            background: #0d1117;
            border: 1px solid #30363d;
            border-radius: 12px;
            overflow: hidden;
        }
        .card-header {
            padding: 12px 18px;
            background: rgba(0, 255, 136, 0.08);
            border-bottom: 1px solid #30363d;
            color: #00ff88;
            font-weight: 700;
            display: flex;
            justify-content: space-between;
            gap: 10px;
            flex-wrap: wrap;
        }
        .card-body { padding: 14px 18px; }
        .row {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            padding: 9px 0;
            border-bottom: 1px solid #21262d;
            flex-wrap: wrap;
        }
        .row:last-child { border-bottom: none; }
        .label { color: #8b949e; }
        .value { color: #e6edf3; font-weight: 600; word-break: break-all; text-align: right; }
        .download-btn {
            width: 100%;
            margin-top: 14px;
            padding: 12px;
            background: transparent;
            color: #00a8ff;
            border: 2px solid #00a8ff;
            border-radius: 10px;
            font-weight: 700;
            cursor: pointer;
        }
        @media (max-width: 550px) {
            .input-group { flex-direction: column; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="top-banner">⚡ Hacker Adarsh Maurya ⚡</div>
        <header>
            <h1>Dark Web OSINT Tool</h1>
            <div class="tagline">Multi-Endpoint Lookup Dashboard</div>
        </header>

        <div class="search-box">
            <div class="select-group">
                <select id="lookupType" onchange="updatePlaceholder()">
                    <option value="num_in">📱 Number Info</option>
                    <option value="aadhar_info">🪪 Aadhar Info</option>
                    <option value="aadhar_family">👨‍👩‍👧 Aadhar Family Info</option>
                    <option value="num_to_aadhar">🔢 Number to Aadhar</option>
                    <option value="num_to_aadhar_v2">🔁 Number to Aadhar + Alt Number</option>
                    <option value="num_deep">📡 Number Info Deep</option>
                    <option value="num_hitek">⚡ Number Info Advance Hitek</option>
                    <option value="tg_user">✈️ Telegram Username to Number</option>
                    <option value="tg_id">🆔 Telegram User ID to Number</option>
                    <option value="upi_info">💳 UPI Info</option>
                    <option value="num_to_upi">📲 Number to UPI</option>
                    <option value="ifsc_info">🏦 IFSC Info</option>
                    <option value="pincode_info">📍 Pincode Info</option>
                    <option value="gst_to_pan">🧾 GST to PAN</option>
                    <option value="pan_to_gst">📄 PAN to GST</option>
                    <option value="pan_photo">🖼️ PAN to Photo + Full Details</option>
                    <option value="voter_info">🗳️ Voter Info Advance</option>
                </select>
            </div>

            <div class="input-group">
                <input type="text" id="queryInput" placeholder="Enter phone number (e.g. 9876543210)" autocomplete="off">
                <button id="searchBtn" onclick="doLookup()">🔍 Search</button>
            </div>

            <div class="spinner" id="spinner">Fetching lookup result...</div>
            <div class="error-box" id="errorBox"></div>
            <div id="result"></div>
        </div>
    </div>

    <script>
        const PLACEHOLDERS = {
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

        let lastResult = null;
        let lastQuery = null;

        function updatePlaceholder() {
            const type = document.getElementById("lookupType").value;
            document.getElementById("queryInput").placeholder = PLACEHOLDERS[type] || "Enter query";
        }

        function findPhoto(obj) {
            if (!obj || typeof obj !== "object") return null;
            for (const [k, v] of Object.entries(obj)) {
                if (typeof v === "string" && /photo|image|avatar/i.test(k) && /^https?:\/\//.test(v)) {
                    return v;
                }
                if (v && typeof v === "object") {
                    const found = findPhoto(v);
                    if (found) return found;
                }
            }
            return null;
        }

        function renderData(data, query, type) {
            lastResult = data;
            lastQuery = query;
            const resultDiv = document.getElementById("result");
            resultDiv.innerHTML = "";

            const card = document.createElement("div");
            card.className = "card";

            const header = document.createElement("div");
            header.className = "card-header";
            header.innerHTML = `<span>📋 ${type} — ${query}</span><a href="#" onclick="downloadJson(); return false;" style="color:#00a8ff;text-decoration:none;">⬇️ JSON</a>`;
            card.appendChild(header);

            const body = document.createElement("div");
            body.className = "card-body";

            const photo = findPhoto(data);
            if (photo) {
                const img = document.createElement("img");
                img.src = photo;
                img.style.cssText = "display:block;margin:0 auto 14px;width:120px;height:120px;border-radius:50%;object-fit:cover;border:2px solid #00ff88;";
                body.appendChild(img);
            }

            function walk(obj, prefix = "") {
                if (obj === null || obj === undefined) return;
                if (typeof obj !== "object") {
                    const row = document.createElement("div");
                    row.className = "row";
                    row.innerHTML = `<span class="label">${prefix || "Result"}</span><span class="value">${String(obj)}</span>`;
                    body.appendChild(row);
                    return;
                }
                for (const [k, v] of Object.entries(obj)) {
                    if (v === null || v === "" || v === "null") continue;
                    const label = prefix ? `${prefix} → ${k}` : k;
                    if (typeof v === "object") {
                        walk(v, label);
                    } else {
                        const row = document.createElement("div");
                        row.className = "row";
                        const valHtml = /^https?:\/\//.test(String(v))
                            ? `<a href="${v}" target="_blank" style="color:#00a8ff;">${v}</a>`
                            : String(v);
                        row.innerHTML = `<span class="label">${label}</span><span class="value">${valHtml}</span>`;
                        body.appendChild(row);
                    }
                }
            }

            walk(data);
            card.appendChild(body);
            resultDiv.appendChild(card);

            const dlBtn = document.createElement("button");
            dlBtn.className = "download-btn";
            dlBtn.textContent = "⬇️ Download JSON Report";
            dlBtn.onclick = downloadJson;
            resultDiv.appendChild(dlBtn);

            resultDiv.classList.add("on");
        }

        function downloadJson() {
            if (!lastResult) return;
            const blob = new Blob([JSON.stringify(lastResult, null, 2)], { type: "application/json" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `osint_${lastQuery || "report"}.json`;
            a.click();
            URL.revokeObjectURL(url);
        }

        async function doLookup() {
            const type = document.getElementById("lookupType").value;
            const query = document.getElementById("queryInput").value.trim();
            const spinner = document.getElementById("spinner");
            const errorBox = document.getElementById("errorBox");
            const resultDiv = document.getElementById("result");
            const btn = document.getElementById("searchBtn");

            errorBox.classList.remove("on");
            resultDiv.classList.remove("on");
            resultDiv.innerHTML = "";
            lastResult = null;

            if (!query) {
                errorBox.textContent = "❌ Query value enter karo.";
                errorBox.classList.add("on");
                return;
            }

            btn.disabled = true;
            spinner.classList.add("on");

            try {
                const res = await fetch("/api/lookup", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ type, query })
                });
                const data = await res.json();
                if (!res.ok || data.error) {
                    errorBox.textContent = "❌ " + (data.error || `HTTP ${res.status}`);
                    errorBox.classList.add("on");
                } else {
                    renderData(data, query, type);
                }
            } catch (err) {
                errorBox.textContent = "❌ Network error.";
                errorBox.classList.add("on");
            } finally {
                btn.disabled = false;
                spinner.classList.remove("on");
            }
        }

        document.getElementById("queryInput").addEventListener("keypress", (e) => {
            if (e.key === "Enter") doLookup();
        });
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/lookup", methods=["POST"])
def lookup():
    payload = request.get_json(silent=True) or {}
    lookup_type = payload.get("type", "num_in")
    query = str(payload.get("query", "")).strip()

    endpoint = API_ENDPOINTS.get(lookup_type)
    if not endpoint:
        return jsonify({"error": "Invalid lookup type."}), 400
    if not query:
        return jsonify({"error": "Query cannot be empty."}), 400

    params = {"key": API_KEY, endpoint["param"]: query}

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
            return jsonify({"error": f"API Error {resp.status_code}", "details": data}), 502
        return jsonify(data)
    except requests.exceptions.Timeout:
        return jsonify({"error": "API request timed out."}), 504
    except Exception as exc:
        return jsonify({"error": f"Request failed: {exc}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
