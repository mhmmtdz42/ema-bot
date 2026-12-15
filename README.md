import requests
import pandas as pd
import os

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

HARIC = ['USDT','USDC','FDUSD','TUSD','DAI','USDP','EUR','BRL','USD1']

def telegram_gonder(mesaj):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": mesaj}, timeout=10)
    except:
        pass

def tara():
    print("Tarama basladi - BINANCE GLOBAL SPOT USDT - SADECE EMA - 15m")
    BASE = "https://api.binance.com"
    coins = requests.get(f"{BASE}/api/v3/exchangeInfo", timeout=15).json()['symbols']
    try_list = []
    for s in coins:
        if s['quoteAsset'] != 'USDT':
            continue
        if s['status'] != 'TRADING':
            continue
        if 'SPOT' not in s['permissions']:
            continue
        base = s['baseAsset']
        sym = s['symbol']
        if base in HARIC:
            continue
        if sym.endswith('UPUSDT') or sym.endswith('DOWNUSDT') or sym.endswith('BULLUSDT') or sym.endswith('BEARUSDT'):
            continue
        try_list.append(sym)
    print(f"Taranacak USDT coini: {len(try_list)}")
    bulunan = []
    for symbol in try_list:
        try:
            data = requests.get(f"{BASE}/api/v3/klines?symbol={symbol}&interval=15m&limit=250", timeout=15).json()
            df = pd.DataFrame(data, columns=['time','open','high','low','close','vol','a','b','c','d','e','f'])
            df['close'] = df['close'].astype(float)
            df['ema7'] = df['close'].ewm(span=7, adjust=False).mean()
            df['ema99'] = df['close'].ewm(span=99, adjust=False).mean()
            son = df.iloc[-1]
            onceki = df.iloc[-2]
            # SADECE EMA KESİŞİMİ
            kesisim = onceki['ema7'] < onceki['ema99'] and son['ema7'] > son['ema99']
            if kesisim:
                msg = f"🚀 BUY: {symbol} | Fiyat: {son['close']} USDT | EMA7 EMA99'u kesti (15m)"
                bulunan.append(msg)
                telegram_gonder(msg)
        except:
            continue
    if bulunan:
        telegram_gonder("📊 BINANCE GLOBAL SPOT USDT - EMA BUY (15m)\n\n" + "\n".join(bulunan[:20]))
    print("Bitti, bulunan:", len(bulunan))

tara()
