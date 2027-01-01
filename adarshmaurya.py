import os
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

API_URL = "https://prabhanjan-lifetime.vercel.app/api/number"
API_KEY = "Prabhanjan-Exploits"

# HTML aur Frontend Code (Multi-Search Option Added)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PhoneOSINT — Multi-Target Lookup</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #0a0e17;
            color: #c9d1d9;
            min-height: 100vh;
            overflow-x: hidden;
        }
        .bg-animation {
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            background: radial-gradient(circle at 20% 50%, rgba(0,255,136,0.06), transparent 40%),
                        radial-gradient(circle at 80% 20%, rgba(0,150,255,0.06), transparent 40%),
                        radial-gradient(circle at 50% 80%, rgba(255,0,128,0.04), transparent 40%);
            z-index: -1;
        }
        .container { max-width: 700px; margin: 0 auto; padding: 30px 20px; }
        
        .top-banner {
            text-align: center;
            margin-bottom: 20px;
            padding: 10px;
            background: rgba(0, 255, 136, 0.05);
            border: 1px dashed rgba(0, 255, 136, 0.3);
            border-radius: 8px;
        }
        .top-banner span {
            font-size: 0.9em;
            color: #00ff88;
            font-weight: 600;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        header { text-align: center; margin-bottom: 30px; }
        .logo { font-size: 3em; }
        h1 {
            font-size: 2.2em; font-weight: 800; letter-spacing: 1px;
            background: linear-gradient(90deg, #00ff88, #00a8ff);
            -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
        }
        .tagline { color: #8b949e; margin-top: 8px; font-size: 0.95em; }
        .search-box {
            background: rgba(22, 27, 34, 0.8);
            border: 1px solid #30363d;
            border-radius: 16px;
            padding: 30px;
            backdrop-filter: blur(10px);
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }
        .filter-group {
            margin-bottom: 15px;
        }
        select#searchType {
            width: 100%;
            padding: 12px 16px;
            background: #0d1117;
            color: #00ff88;
            border: 1px solid #30363d;
            border-radius: 10px;
            font-size: 1em;
            outline: none;
            cursor: pointer;
            transition: 0.3s;
        }
        select#searchType:focus { border-color: #00ff88; box-shadow: 0 0 10px rgba(0,255,136,0.2); }
        
        .input-group { display: flex; gap: 10px; }
        input#queryInput {
            flex: 1; padding: 16px 20px; font-size: 1.1em;
            background: #0d1117; color: #00ff88;
            border: 1px solid #30363d; border-radius: 10px;
            outline: none; letter-spacing: 1px; transition: 0.3s;
        }
        input#queryInput:focus { border-color: #00ff88; box-shadow: 0 0 15px rgba(0,255,136,0.2); }
        button#searchBtn {
            padding: 16px 32px; font-size: 1em; font-weight: 700;
            background: linear-gradient(135deg, #00ff88, #00a8ff);
            color: #0a0e17; border: none; border-radius: 10px;
            cursor: pointer; transition: 0.3s; white-space: nowrap;
        }
        button#searchBtn:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,255,136,0.4); }
        button#searchBtn:disabled { opacity: 0.6; cursor: wait; }
        
        .spinner { display: none; text-align: center; margin-top: 30px; color: #8b949e; }
        .spinner.on { display: block; }
        .loader {
            width: 40px; height: 40px; margin: 0 auto 10px;
            border: 4px solid #30363d; border-top: 4px solid #00ff88;
            border-radius: 50%; animation: spin 0.8s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        
        #result { margin-top: 30px; display: none; }
        #result.on { display: block; animation: slideUp 0.4s ease; }
        @keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        
        .card {
            background: #161b22; border: 1px solid #30363d;
            border-radius: 12px; margin-bottom: 12px; overflow: hidden;
        }
        .card-header {
            padding: 14px 20px; background: rgba(0,255,136,0.05);
            border-bottom: 1px solid #30363d; font-weight: 700; color: #00ff88;
            display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
        }
        .card-body { padding: 16px 20px; }
        .row {
            display: flex; justify-content: space-between; padding: 10px 0;
            border-bottom: 1px solid #21262d; flex-wrap: wrap; gap: 5px;
        }
        .row:last-child { border-bottom: none; }
        .row .label { color: #8b949e; }
        .row .value { color: #e6edf3; font-weight: 600; text-align: right; word-break: break-all; }
        
        .download-btn {
            display: flex; align-items: center; justify-content: center; gap: 8px;
            width: 100%; margin-top: 20px; padding: 12px 28px;
            background: transparent; color: #00a8ff;
            border: 2px solid #00a8ff; border-radius: 10px;
            font-size: 0.95em; font-weight: 700; cursor: pointer; transition: 0.3s;
        }
        .download-btn:hover {
            background: #00a8ff; color: #0a0e17;
            box-shadow: 0 4px 15px rgba(0,168,255,0.4);
        }
        .error-box {
            background: rgba(255,68,68,0.1); border: 1px solid #f85149;
            color: #f85149; padding: 16px 20px; border-radius: 10px;
            margin-top: 25px; display: none; text-align: center;
        }
        .error-box.on { display: block; animation: slideUp 0.3s ease; }
        
        footer {
            text-align: center; margin-top: 60px; color: #484f58;
            font-size: 0.85em; line-height: 1.8; padding-bottom: 30px;
        }
        @media (max-width: 550px) {
            .input-group { flex-direction: column; }
            h1 { font-size: 1.7em; }
        }
    </style>
</head>
<body>
    <div class="bg-animation"></div>
    <div class="container">
        
        <div class="top-banner">
            <span>⚡ Developed by Hacker Adarsh Maurya ⚡</span>
        </div>

        <header>
            <div class="logo">🕵️</div>
            <h1>PhoneOSINT</h1>
            <div class="tagline">Advanced Multi-Target Intelligence & Lookup Hub</div>
        </header>
        
        <div class="search-box">
            <div class="filter-group">
                <select id="searchType" onchange="updatePlaceholder()">
                    <option value="num">📞 Number to Information</option>
                    <option value="aadhaar">🗃️ Aadhaar Information</option>
                    <option value="email">📧 Email Information</option>
                    <option value="query">🔍 Other Information & More</option>
                </select>
            </div>
            
            <div class="input-group">
                <input type="text" id="queryInput" placeholder="Enter 10-digit phone number (e.g. 9876543210)" autocomplete="off">
                <button id="searchBtn" onclick="doLookup()">🔍 Search</button>
            </div>
            
            <div class="spinner" id="spinner">
                <div class="loader"></div>
                <p>Target ki details fetch ho rahi hain...</p>
            </div>
            <div class="error-box" id="errorBox"></div>
            <div id="result"></div>
        </div>
        
        <footer>
            ⚡ PhoneOSINT v3.0 | Made with 💚 by Adarsh Maurya<br>
            ⚠️ Sirf legitimate OSINT ke liye use karein.
        </footer>
    </div>

    <script>
        let lastResult = null;
        let lastQuery = null;

        function updatePlaceholder() {
            const type = document.getElementById('searchType').value;
            const input = document.getElementById('queryInput');
            input.value = '';
            if (type === 'num') {
                input.placeholder = 'Enter 10-digit phone number (e.g. 9876543210)';
            } else if (type === 'aadhaar') {
                input.placeholder = 'Enter Aadhaar or ID details...';
            } else if (type === 'email') {
                input.placeholder = 'Enter email address...';
            } else {
                input.placeholder = 'Enter query / keyword...';
            }
        }

        function renderData(data, query) {
            lastResult = data;
            lastQuery = query;
            const resultDiv = document.getElementById('result');
            resultDiv.innerHTML = '';
            const card = document.createElement('div');
            card.className = 'card';
            const header = document.createElement('div');
            header.className = 'card-header';
            header.innerHTML = `📋 &nbsp;Intelligence Report &nbsp;—&nbsp; ${query} &nbsp;<a href="#" onclick="downloadJson(); return false;" style="margin-left:auto;color:#00a8ff;font-size:0.8em;text-decoration:none;">⬇️ JSON</a>`;
            card.appendChild(header);
            const body = document.createElement('div');
            body.className = 'card-body';
            
            function findPhoto(obj) {
                for (const [k, v] of Object.entries(obj)) {
                    if (typeof v === 'string' && /photo|image|avatar/i.test(k) && /^https?:\\//.test(v)) return v;
                    if (typeof v === 'object' && v !== null) {
                        const found = findPhoto(v);
                        if (found) return found;
                    }
                }
                return null;
            }
            const photo = findPhoto(data);
            if (photo) {
                const img = document.createElement('img');
                img.src = photo;
                img.style.cssText = 'display:block;margin:0 auto 15px;width:120px;height:120px;border-radius:50%;object-fit:cover;border:3px solid #00ff88;';
                body.appendChild(img);
            }
            
            function walk(obj) {
                Object.entries(obj).forEach(([key, val]) => {
                    if (val === null || val === '' || val === 'null') return;
                    if (typeof val === 'string' && /^https?:\\//.test(val) && /photo|image|avatar/i.test(key)) return;
                    const label = document.createElement('div');
                    label.className = 'row';
                    const niceKey = key.replace(/[_.]/g, ' ').replace(/\\b\\w/g, c => c.toUpperCase());
                    if (typeof val === 'object') {
                        label.innerHTML = `<span class="label">📁 ${niceKey}</span>`;
                        body.appendChild(label);
                        walk(val);
                    } else {
                        let displayVal = val;
                        if (typeof val === 'string' && /^https?:\\//.test(val)) {
                            displayVal = `<a href="${val}" target="_blank" style="color:#00a8ff;">${val}</a>`;
                        }
                        label.innerHTML = `<span class="label">${niceKey}</span><span class="value">${displayVal}</span>`;
                        body.appendChild(label);
                    }
                });
            }
            walk(data);
            card.appendChild(body);
            resultDiv.appendChild(card);
            
            const dlBtn = document.createElement('button');
            dlBtn.className = 'download-btn';
            dlBtn.innerHTML = '⬇️ Download JSON Report';
            dlBtn.onclick = downloadJson;
            resultDiv.appendChild(dlBtn);
            resultDiv.classList.add('on');
        }

        function downloadJson() {
            if (!lastResult) return;
            const safeName = String(lastQuery || 'report').replace(/[^a-zA-Z0-9_-]/g, '_');
            const blob = new Blob([JSON.stringify(lastResult, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `osint_${safeName}.json`;
            a.click();
            URL.revokeObjectURL(url);
        }

        async function doLookup() {
            const searchType = document.getElementById('searchType').value;
            const query = document.getElementById('queryInput').value.trim();
            const spinner = document.getElementById('spinner');
            const errorBox = document.getElementById('errorBox');
            const resultDiv = document.getElementById('result');
            const btn = document.getElementById('searchBtn');
            
            errorBox.classList.remove('on');
            resultDiv.classList.remove('on');
            resultDiv.innerHTML = '';
            lastResult = null;
            
            if (!query) {
                errorBox.textContent = '❌ Kripya value enter karein!';
                errorBox.classList.add('on');
                return;
            }
            
            btn.disabled = true;
            btn.textContent = '⏳ Searching...';
            spinner.classList.add('on');
            
            try {
                const res = await fetch('/api/lookup', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ type: searchType, query: query })
                });
                const data = await res.json();
                if (data.error) {
                    errorBox.textContent = '❌ ' + data.error;
                    errorBox.classList.add('on');
                } else if (Object.keys(data).length === 0) {
                    errorBox.textContent = '😕 Koi data nahi mila is query pe!';
                    errorBox.classList.add('on');
                } else {
                    renderData(data, query);
                }
            } catch (e) {
                errorBox.textContent = '❌ Network error! Internet connection check karein.';
                errorBox.classList.add('on');
            } finally {
                btn.disabled = false;
                btn.textContent = '🔍 Search';
                spinner.classList.remove('on');
            }
        }
        
        document.getElementById('queryInput').addEventListener('keypress', e => {
            if (e.key === 'Enter') doLookup();
        });
    </script>
</body>
</html>
"""

def normalize_number(query: str) -> str:
    digits = "".join(ch for ch in query if ch.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    return digits or query

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/lookup", methods=["POST"])
def lookup():
    data = request.get_json() or {}
    search_type = data.get("type", "num")
    query = data.get("query", "").strip()

    if not query:
        return jsonify({"error": "Query cannot be empty!"}), 400

    param_key = "number" if search_type == "num" else search_type
    formatted_query = normalize_number(query) if search_type == "num" else query

    params = {
        "key": API_KEY,
        param_key: formatted_query,
    }

    try:
        r = requests.get(
            API_URL,
            params=params,
            headers={"User-Agent": "Mozilla/5.0 PhoneOSINT/3.0"},
            timeout=15,
        )
        if r.status_code == 200:
            try:
                return jsonify(r.json())
            except ValueError:
                return jsonify({
                    "error": "API ne valid JSON nahi bheja.",
                    "raw": r.text[:500],
                }), 502
        return jsonify({
            "error": f"API Error: {r.status_code}",
            "raw": r.text[:300],
        }), 502
    except requests.exceptions.Timeout:
        return jsonify({"error": "API timeout! Thodi der baad try karein."}), 504
    except Exception as e:
        return jsonify({"error": f"Something went wrong: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
