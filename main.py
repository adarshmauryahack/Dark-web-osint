import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(name)

API_KEY = os.environ.get("OSINT_API_KEY", "ADITYA-LIFE-ADARSH-UG2HAUQW")
API_URL = f"https://geniushacker.vercel.app/api/number/{API_KEY}"

def clean_number(number: str) -> str:
"""Sirf digits rakho"""
return "".join(c for c in number if c.isdigit())

@app.route("/")
def index():
return render_template("index.html")

@app.route("/api/lookup", methods=["POST"])
def lookup():
data = request.get_json()
number = clean_number(data.get("number", ""))

if not (10 <= len(number) <= 13):  
    return jsonify({"error": "Invalid number! Kam se kam 10 digits daalein."}), 400  

try:  
    r = requests.get(  
        API_URL,  
        params={"number": number},  
        headers={"User-Agent": "Mozilla/5.0 PhoneOSINT/2.0"},  
        timeout=15,  
    )  
    if r.status_code == 200:  
        return jsonify(r.json())  
    return jsonify({"error": f"API Error: {r.status_code}"}), 502  
except requests.exceptions.Timeout:  
    return jsonify({"error": "API timeout! Thodi der baad try karein."}), 504  
except Exception as e:  
    return jsonify({"error": f"Something went wrong: {str(e)}"}), 500

if name == "main":
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)