"""Local test page for singularity-payments (sandbox only).

    pip install -e . "flask[async]"
    python examples/playground.py        then open http://127.0.0.1:5000

Simulated callbacks work with no credentials. STK push, query and QR need
MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET, MPESA_PASSKEY, MPESA_SHORTCODE and
MPESA_CALLBACK_URL (https://<tunnel>/api/mpesa/callback/) in .env.
With a tunnel such as ngrok, also set BEHIND_PROXY=1.
"""
import os
import uuid
from collections import deque

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, request
from werkzeug.middleware.proxy_fix import ProxyFix

from singularity_payments.flask import create_mpesa_flask

load_dotenv()
app = Flask(__name__)
if os.getenv("BEHIND_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

events = deque(maxlen=50)
seen = set()


def is_duplicate(checkout_id):
    # In-memory for testing only. A real app needs a database unique key.
    if checkout_id in seen:
        events.appendleft(f"Duplicate ignored: {checkout_id}")
        return True
    seen.add(checkout_id)
    return False


config = {
    "consumerKey": os.getenv("MPESA_CONSUMER_KEY", ""),
    "consumerSecret": os.getenv("MPESA_CONSUMER_SECRET", ""),
    "passkey": os.getenv("MPESA_PASSKEY", ""),
    "shortcode": os.getenv("MPESA_SHORTCODE", "174379"),
    "callbackUrl": os.getenv("MPESA_CALLBACK_URL", ""),
    "environment": "sandbox",
}
client = create_mpesa_flask(app, config, {"callbackOptions": {
    "on_success": lambda d: events.appendleft(f"Success: {d.mpesa_receipt_number}, KES {d.amount}"),
    "on_failure": lambda d: events.appendleft(f"Failed: {d.error_message}"),
    "is_duplicate": is_duplicate,
}})

PAGE = """<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Singularity Payments playground</title>
<style>
 :root{color-scheme:light dark}
 body{font:16px system-ui;max-width:640px;margin:2rem auto;padding:0 1rem}
 fieldset{margin-bottom:1rem} input,button{font:inherit;padding:.4rem;margin:.2rem}
 pre{white-space:pre-wrap;border:1px solid #888;padding:.6rem}
</style>
<h1>SDK playground (sandbox)</h1>
<fieldset><legend>STK push</legend>
 <input id="phone" placeholder="2547XXXXXXXX"><input id="amount" type="number" value="1" min="1">
 <button onclick="run('stk',{phone:phone.value,amount:amount.value})">Send prompt</button></fieldset>
<fieldset><legend>STK query</legend>
 <input id="cid" placeholder="CheckoutRequestID">
 <button onclick="run('query',{id:cid.value})">Check status</button></fieldset>
<fieldset><legend>Dynamic QR</legend>
 <button onclick="run('qr',{amount:amount.value})">Generate QR data</button></fieldset>
<fieldset><legend>Simulated callbacks (no credentials needed)</legend>
 <button onclick="run('simulate',{kind:'success'})">Success</button>
 <button onclick="run('simulate',{kind:'cancel'})">User cancelled</button>
 <button onclick="run('simulate',{kind:'duplicate'})">Same callback twice</button></fieldset>
<h2>Response</h2><pre id="out">-</pre>
<h2>Callback events</h2><pre id="log">-</pre>
<script>
async function run(action, body){
  out.textContent = 'Working...';
  try {
    const r = await fetch('/play/' + action, {method:'POST',
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
    const data = await r.json();
    out.textContent = JSON.stringify(data, null, 2);
    if (data.CheckoutRequestID) cid.value = data.CheckoutRequestID;
  } catch (e) { out.textContent = String(e); }
  refresh();
}
async function refresh(){
  const r = await fetch('/play/events');
  log.textContent = (await r.json()).join('\\n') || '-';
}
setInterval(refresh, 3000);
</script>"""


@app.before_request
def local_only():
    # The page and its actions are never served through a public tunnel.
    public = request.path.startswith("/api/mpesa/")
    if not public and request.host.split(":")[0] not in ("127.0.0.1", "localhost"):
        abort(403)


@app.get("/")
def index():
    return PAGE


@app.get("/play/events")
def list_events():
    return jsonify(list(events))


def callback_body(code, checkout_id):
    body = {"MerchantRequestID": "sim", "CheckoutRequestID": checkout_id,
            "ResultCode": code, "ResultDesc": "simulated"}
    if code == 0:
        body["CallbackMetadata"] = {"Item": [
            {"Name": "Amount", "Value": 1},
            {"Name": "MpesaReceiptNumber", "Value": "SIM123"}]}
    return {"Body": {"stkCallback": body}}


@app.post("/play/<action>")
async def play(action):
    if not request.is_json:
        abort(415)
    data = request.get_json()
    try:
        if action == "simulate":
            body = callback_body(1032 if data["kind"] == "cancel" else 0, uuid.uuid4().hex)
            for _ in range(2 if data["kind"] == "duplicate" else 1):
                await client.callbackHandler.handle_callback(body)
            return jsonify({"sent": body})
        if action == "stk":
            return jsonify(await client.stkPush({
                "phoneNumber": data["phone"], "amount": float(data["amount"]),
                "accountReference": "Test", "transactionDesc": "Test"}))
        if action == "query":
            return jsonify(await client.stkQuery({"CheckoutRequestID": data["id"]}))
        if action == "qr":
            return jsonify(await client.generateDynamicQR({
                "merchantName": "Test Shop", "refNo": "INV001",
                "amount": float(data["amount"]), "transactionType": "BG",
                "creditPartyIdentifier": config["shortcode"], "size": "300"}))
        abort(404)
    except Exception as error:
        return jsonify({"error": type(error).__name__, "message": str(error)}), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)