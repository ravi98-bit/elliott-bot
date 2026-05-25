import ccxt
import pandas as pd
import requests
import time

# ඔබේ තොරතුරු
TELEGRAM_BOT_TOKEN = '8985070206:AAGdfmPuujzWKH-e8FD2EXYvrftrotMG1og'
TELEGRAM_CHAT_ID = '1385814736'

# Bybit Futures සම්බන්ධ කිරීම
exchange = ccxt.bybit({'options': {'defaultType': 'linear'}})

def get_last_update_id():
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    res = requests.get(url).json()
    if res['result']:
        return res['result'][-1]['update_id']
    return 0

def get_message():
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates?offset={last_id + 1}"
    res = requests.get(url).json()
    if res['result']:
        return res['result'][-1]['message']['text'], res['result'][-1]['update_id']
    return None, None

def analyze_coin(symbol):
    try:
        bars = exchange.fetch_ohlcv(symbol, timeframe='1h', limit=50)
        df = pd.DataFrame(bars, columns=['t', 'o', 'h', 'l', 'c', 'v'])
        curr = df['c'].iloc[-1]
        low, high = df['l'].min(), df['h'].max()
        
        # සරල Elliott Wave මට්ටම්
        fib = high - low
        buy_zone = high - (fib * 0.618)
        
        return f"📊 *{symbol} Analysis*\nPrice: {curr}\nBuy Zone: {buy_zone:.2f}\nRange: {low:.2f} - {high:.2f}"
    except Exception as e:
        return f"Error: {e}"

last_id = get_last_update_id()
print("🤖 Bot Ready! Telegram එකට Coin නම යවන්න (උදා: BTC/USDT)")

while True:
    msg, update_id = get_message()
    if msg:
        last_id = update_id
        print(f"Analyzing: {msg}")
        result = analyze_coin(msg.upper())
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", 
                      json={"chat_id": TELEGRAM_CHAT_ID, "text": result, "parse_mode": "Markdown"})
    time.sleep(2)