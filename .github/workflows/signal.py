import requests, os, json, time

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
BASE = "https://data-api.binance.vision"

def ema(closes, span):
    k = 2/(span+1)
    out = [closes[0]]
    for c in closes[1:]:
        out.append(c*k + out[-1]*(1-k))
    return out

def macd(closes):
    e12 = ema(closes, 12)
    e26 = ema(closes, 26)
    dif = [a-b for a,b in zip(e12, e26)]
    dea = ema(dif, 9)
    return dif, dea

def telegram(mesaj):
    if not BOT_TOKEN or not CHAT_ID:
        print("Token yok")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": mesaj, "parse_mode": "HTML"}, timeout=10)

def main():
    # Daha önce gönderilenleri tekrar gönderme
    try:
        with open("gonderilen.json") as f:
            gonderilen = set(json.load(f))
    except:
        gonderilen = set()

    tick = requests.get(BASE+"/api/v3/ticker/24hr", timeout=15).json()
    haric = ['USDCUSDT','USD1USDT','FDUSDUSDT','TUSDUSDT','DAIUSDT','USDPUSDT','BFUSDUSDT']
    usdt = [t for t in tick if t['symbol'].endswith('USDT')
            and not t['symbol'].endswith('UPUSDT')
            and not t['symbol'].endswith('DOWNUSDT')
            and not t['symbol'].endswith('BULLUSDT')
            and not t['symbol'].endswith('BEARUSDT')
            and t['symbol'] not in haric
            and float(t['quoteVolume']) > 5000000
            and int(t['count']) > 2000
            and abs(float(t['priceChangePercent'])) > 0.05]
    usdt = sorted(usdt, key=lambda x: float(x['quoteVolume']), reverse=True)[:60]

    yeni = 0
    for t in usdt:
        sym = t['symbol']
        try:
            kl = requests.get(f"{BASE}/api/v3/klines?symbol={sym}&interval=15m&limit=110", timeout=15).json()
            closes = [float(c[4]) for c in kl]
            # Son mum taze mi?
            if time.time()*1000 - kl[-1][0] > 3600000:
                continue
            e7 = ema(closes, 7)
            e99 = ema(closes, 99)
            dif, dea = macd(closes)

            yeni_al = e7[-2] < e99[-2] and e7[-1] >= e99[-1] and dif[-1] > dea[-1]
            yeni_sat = e7[-2] > e99[-2] and e7[-1] <= e99[-1] and dif[-1] < dea[-1]

            if not yeni_al and not yeni_sat:
                continue

            anahtar = f"{sym}_15m_{'AL' if yeni_al else 'SAT'}_{kl[-1][0]}"
            if anahtar in gonderilen:
                continue

            gonderilen.add(anahtar)
            fiyat = closes[-1]
            if yeni_al:
                mesaj = f"🟢 <b>AL SİNYALİ - {sym}</b>\n\n💰 Fiyat: <b>${fiyat}</b>\n📊 Zaman: 15m - {time.strftime('%d %b %H:%M')}\n\n✅ EMA7 ({e7[-1]:.4f}) EMA99 ({e99[-1]:.4f}) üstüne çıktı\n✅ MACD DIF ({dif[-1]:.4f}) DEA ({dea[-1]:.4f}) üstünde\n\n🔗 https://mhmtdz42.github.io/ema-bot/"
            else:
                mesaj = f"🔴 <b>SAT SİNYALİ - {sym}</b>\n\n💰 Fiyat: <b>${fiyat}</b>\n📊 Zaman: 15m - {time.strftime('%d %b %H:%M')}\n\n⚠️ EMA7 ({e7[-1]:.4f}) EMA99 ({e99[-1]:.4f}) altına indi\n⚠️ MACD DIF ({dif[-1]:.4f}) DEA ({dea[-1]:.4f}) altında\n\n🔗 https://mhmtdz42.github.io/ema-bot/"

            telegram(mesaj)
            print("Gönderildi:", sym, "AL" if yeni_al else "SAT")
            yeni += 1
            time.sleep(0.5)
        except Exception as e:
            print(sym, "hata", e)
            continue

    # gonderilen.json'u güncelle - ama GitHub Actions'ta kalıcı değil, o yüzden her çalışmada son 2 saati kontrol ediyoruz
    # Bu dosyayı commitlersek tekrarı engelleriz, şimdilik logda kalsın
    print(f"Toplam {yeni} yeni sinyal")

if __name__ == "__main__":
    main()
