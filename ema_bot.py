import requests
import pandas as pd
import time

TOKEN = "9233262634:AAGb9cv5RmfmXEIs6EJ7TwlTOnlMh0IjUYk"
CHAT_ID = "5017199481"

def telegram_gonder(mesaj):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": mesaj}, timeout=10)
    except:
        pass

def ema_hesapla(df, periyot):
    return df['close'].ewm(span=periyot, adjust=False).mean()

def tara():
    print("Tarama basladi...")
    atlanacak = ["USDCUSDT","USDTUSDT","FDUSDUSDT","USDEUSDT","DAIUSDT","TUSDUSDT","USD1USDT"]
    try:
        coins = requests.get("https://api.binance.com/api/v3/exchangeInfo", timeout=10).json()['symbols']
    except:
        return
    usdt_list = [s['symbol'] for s in coins if s['quoteAsset']=='USDT' and s['status']=='TRADING' and s['symbol'] not in atlanacak]
    bulunan = []
    for symbol in usdt_list[:100]:
        try:
            data = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1h&limit=250", timeout=10).json()
            df = pd.DataFrame(data, columns=['time','open','high','low','close','vol','a','b','c','d','e','f'])
            df['close'] = df['close'].astype(float)
            df['ema20'] = ema_hesapla(df, 20)
            df['ema50'] = ema_hesapla(df, 50)
            df['ema200'] = ema_hesapla(df, 200)
            son = df.iloc[-1]
            onceki = df.iloc[-2]
            if onceki['ema20'] < onceki['ema50'] and son['ema20'] > son['ema50']:
                msg = f"🚀 GOLDEN CROSS: {symbol} | Fiyat: {son['close']}"
                bulunan.append(msg)
                telegram_gonder(msg)
            elif son['close'] > son['ema200'] and son['ema20'] > son['ema50']:
                bulunan.append(f"✅ TREND: {symbol} | {son['close']}")
        except:
            continue
    if bulunan:
        ozet = "📊 EMA TARAMA (1H)\n\n" + "\n".join(bulunan[:20])
        telegram_gonder(ozet)
        print(ozet)
    else:
        print("Sinyal yok")
    print("Tarama bitti")

# Her saat basi tara
while True:
    tara()
    print("1 saat bekleniyor...")
    time.sleep(3600) 	