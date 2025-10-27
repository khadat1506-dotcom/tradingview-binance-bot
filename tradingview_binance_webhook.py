from flask import Flask, request, jsonify
import hmac, hashlib, time, requests, os

app = Flask(__name__)

API_KEY = os.getenv("BINANCE_API_KEY")
SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    print("Received alert:", data)

    signal = data.get("signal")
    symbol = data.get("symbol", "BTCUSDT")
    amount = float(data.get("amount", 0.001))

    if signal == "BUY":
        order = place_order(symbol, "BUY", amount)
    elif signal == "SELL":
        order = place_order(symbol, "SELL", amount)
    else:
        order = {"error": "Invalid signal"}

    return jsonify(order)

def place_order(symbol, side, quantity):
    url = "https://api.binance.com/api/v3/order"
    timestamp = int(time.time() * 1000)
    query = f"symbol={symbol}&side={side}&type=MARKET&quantity={quantity}&timestamp={timestamp}"
    signature = hmac.new(SECRET_KEY.encode(), query.encode(), hashlib.sha256).hexdigest()
    headers = {"X-MBX-APIKEY": API_KEY}
    full_url = f"{url}?{query}&signature={signature}"
    response = requests.post(full_url, headers=headers)
    print(response.json())
    return response.json()

@app.route("/", methods=["GET"])
def home():
    return "TradingView Webhook Bot is running!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
