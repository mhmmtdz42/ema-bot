import requests
import pandas as pd
import os

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def telegram_gonder(mesaj):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": mesaj}, timeout=10)
    except:
        pass

def ema_hesapla(df, periyot):
    return df['close'].ewm(span=periyot, adjust=False).mean()

def tara():
    print("Tarama basladi - Binance TR TRY...")
    try:
        coins = requests.get("https://api.binance.tr/api/v3/exchangeInfo", timeout=10).json()['symbols']
    except:
        print("Binance TR baglanamadi")
        return
    # Sadece TRY olanlar, Binance TR'dekiler
    try_list = [s['symbol'] for s in coins if s['quoteAsset']=='TRY' and s['status']=='TRADING']
    print(f"Bulunan TRY coini: {len(try_list)}")
    bulunan = []
    for symbol in try_list:
        try:
            data = requests.get(f"https://api.binance.tr/api/v3/klines?symbol={symbol}&interval=1h&limit=250", timeout=10).json()
            df = pd.DataFrame(data, columns=['time','open','high','low','close','vol','a','b','c','d','e','f'])
            df['close'] = df['close'].astype(float)
            df['ema20'] = ema_hesapla(df, 20)
            df['ema50'] = ema_hesapla(df, 50)
            df['ema200'] = ema_hesapla(df, 200)
            son = df.iloc[-1]
            onceki = df.iloc[-2]
            if onceki['ema20'] < onceki['ema50'] and son['ema20'] > son['ema50']:
                msg = f"🚀 GOLDEN CROSS: {symbol} | Fiyat: {son['close']} TRY"
                bulunan.append(msg)
                telegram_gonder(msg)
            elif son['close'] > son['ema200'] and son['ema20'] > son['ema50']:
                bulunan.append(f"✅ TREND: {symbol} | {son['close']} TRY")
        except:
            continue
    if bulunan:
        ozet = "📊 EMA TARAMA BINANCE TR (1H - TRY)\n\n" + "\n".join(bulunan[:20])
        telegram_gonder(ozet)
        print(ozet)
    else:
        print("Sinyal yok")
    print("Tarama bitti")

tara()
