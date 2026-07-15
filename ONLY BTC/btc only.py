import ccxt
import time
import telebot

# Token & Chat ID kamu (sama persis)
TELEGRAM_TOKEN = "8648488274:AAFFt2UBG9Z_nZjVClO6DL0WVS1q8YOW_v0"
CHAT_ID = "6052270268"

bot = telebot.TeleBot(TELEGRAM_TOKEN)

def send_telegram_message(message):
    try:
        bot.send_message(CHAT_ID, message)
        print("Notif terkirim:", message)
    except Exception as e:
        print("Error kirim notif:", e)

exchange = ccxt.mexc({
    'enableRateLimit': True,
    'options': {
        'defaultType': 'spot'
    }
})

# FIX: load markets hanya spot (sama persis)
exchange.load_markets(params={'type': 'spot'})

# Pair yang dipantau (sama persis)
symbols = ["BTC/USDT"]

tf = '1m'

# Perubahan utama di sini
length = 50     # <--- UBAH DARI 20 JADI 50
mult = 2.0      # tetap sama (bisa kamu ubah kalau mau)

while True:
    try:
        for symbol in symbols:
            ohlcv = exchange.fetch_ohlcv(symbol, tf, limit=length+1)
            lows = [candle[3] for candle in ohlcv]
            closes = [candle[4] for candle in ohlcv]

            if len(lows) < length:
                print(f"{symbol} - Data belum cukup,S tunggu...")
                time.sleep(30)
                continue

            sma = sum(closes[-length:]) / length
            variance = sum((x - sma) ** 2 for x in closes[-length:]) / length
            stddev = variance ** 0.5
            lower_band = sma - (mult * stddev)
            current_low = lows[-1]

            print(f"{symbol} - Current LOW: {current_low}, Lower BB (50): {lower_band}")

            if current_low <= lower_band:
                message = f"⚠️ {symbol} wick nyentuh Lower BB 50!\nLow candle: {current_low}\nLower Band: {lower_band:.4f}\nClose: {closes[-1]}"
                send_telegram_message(message)

        time.sleep(30)

    except Exception as e:
        print("Error:", e)
        time.sleep(30)