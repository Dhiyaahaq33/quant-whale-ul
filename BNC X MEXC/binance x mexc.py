import asyncio, ccxt, pandas as pd
import time, os, threading, urllib3, json
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
from telebot import TeleBot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================== 🔐 CORE SETTINGS ==================
load_dotenv("DATA.env")
urllib3.disable_warnings()

TOKEN = os.getenv("TOKEN_BNCMEXC")
CHAT_ID = os.getenv("CHAT_ID")

# Trading Config
RESET_BALANCE = 200.0
MARGIN_PER_TRADE_PCT = 0.10
LEVERAGE = 20
MAX_ACTIVE_POSITIONS = 5

# Global State
current_balance = RESET_BALANCE
active_positions = {} 
market_intelligence = {} # Data koin yang layak pantau (untuk Web)
trade_history = []

bot = TeleBot(TOKEN)
app = Flask(__name__)

# ================== 🧠 INTELLIGENCE ENGINE ==================
def get_grade_analysis(ohlcv):
    if len(ohlcv) < 30: return None
    df = pd.DataFrame(ohlcv, columns=['ts','open','high','low','close','volume'])
    
    # RSI & SMA
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rsi = 100 - (100 / (1 + (gain / loss)))
    
    # MPI (Market Power Index) - Rasio volume hijau vs merah
    green_vol = df[df['close'] > df['open']]['volume'].sum()
    red_vol = df[df['close'] < df['open']]['volume'].sum()
    mpi = (green_vol / (green_vol + red_vol)) * 100 if (green_vol + red_vol) > 0 else 50
    
    # Vol Spike
    vol_avg = df['volume'].rolling(20).mean()
    vol_spike = df['volume'].iloc[-1] / vol_avg.iloc[-1] if vol_avg.iloc[-1] > 0 else 0
    
    curr_rsi = rsi.iloc[-1]
    curr_price = df['close'].iloc[-1]
    
    # Penentuan Signal & Grade
    signal = "⚖️ NEUTRAL"
    grade = "C (LOW)"
    
    if curr_rsi < 32: 
        signal = "🚀 ACCUMULATION / BUY"
        if mpi > 65 and vol_spike > 1.5: grade = "A+ (PERFECT)"
        elif mpi > 55: grade = "B (GOOD)"
    elif curr_rsi > 68:
        signal = "🔴 DISTRIBUTION / SELL"
        if mpi < 35 and vol_spike > 1.5: grade = "A+ (PERFECT)"
        elif mpi < 45: grade = "B (GOOD)"

    return {
        'price': curr_price, 'rsi': curr_rsi, 'mpi': mpi, 
        'vol_spike': vol_spike, 'signal': signal, 'grade': grade
    }

# ================== 🐋 GLOBAL SCANNER & EXECUTION ==================
async def global_market_scanner():
    global market_intelligence
    ex = ccxt.binance({'options': {'defaultType': 'future'}})
    while True:
        try:
            markets = await asyncio.to_thread(ex.load_markets)
            symbols = [s for s in markets if s.endswith('/USDT')][:150]
            
            temp_intel = {}
            for s in symbols:
                try:
                    ohlcv = await asyncio.to_thread(ex.fetch_ohlcv, s, '1m', limit=50)
                    analysis = get_grade_analysis(ohlcv)
                    if analysis and analysis['grade'] != "C (LOW)":
                        temp_intel[s] = analysis
                        # Jika Grade A+ Dan Belum Ada Posisi, AUTO ENTRY
                        if analysis['grade'] == "A+ (PERFECT)" and s not in active_positions:
                            if len(active_positions) < MAX_ACTIVE_POSITIONS:
                                await auto_entry(s, analysis)
                except: continue
            market_intelligence = temp_intel
        except: pass
        await asyncio.sleep(45)

async def auto_entry(symbol, data):
    global current_balance
    side = 'LONG' if "BUY" in data['signal'] else 'SHORT'
    margin = current_balance * MARGIN_PER_TRADE_PCT
    entry_p = data['price']
    
    # Multi-TP Calculation
    tp1 = entry_p * 1.01 if side == 'LONG' else entry_p * 0.99
    tp2 = entry_p * 1.02 if side == 'LONG' else entry_p * 0.98
    tp3 = entry_p * 1.05 if side == 'LONG' else entry_p * 0.95
    sl = entry_p * 0.993 if side == 'LONG' else entry_p * 1.007

    active_positions[symbol] = {
        'type': side, 'entry': entry_p, 'margin': margin,
        'amount': (margin * LEVERAGE) / entry_p, 'tp': tp1, 'sl': sl,
        'time': datetime.now().strftime('%H:%M:%S')
    }

    # Kirim Alert Sesuai Format Screenshot
    msg = (
        f"🌟 **BINANCE HIGH-PRIORITY ALERT** 🌟\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🪙 Asset: `{symbol.split('/')[0]}`\n"
        f"🏆 Grade: **{data['grade']}** 🔥\n"
        f"📢 Signal: **{data['signal']}**\n"
        f"💵 Entry: `${entry_p:.6f}`\n"
        f"🎯 **TP1: `${tp1:.6f}`**\n"
        f"🚀 **TP2: `${tp2:.6f}`**\n"
        f"🌌 **TP3: `${tp3:.6f}`**\n"
        f"🐳 Power: `{data['mpi']:.1f}%` | ⚡ Vol: `{data['vol_spike']:.1f}x`"
    )
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📊 View Chart", url=f"https://www.binance.com/en/futures/{symbol.split('/')[0]}USDT"))
    bot.send_message(CHAT_ID, msg, parse_mode='Markdown', reply_markup=markup)

# ================== 📊 WEB DASHBOARD API ==================
@app.route('/')
def home(): return render_template('index.html')

@app.route('/api/intel')
def get_intel():
    # Mengirim data koin-koin potensial ke Web
    return jsonify({
        "balance": current_balance,
        "active": active_positions,
        "opportunities": market_intelligence
    })

# ================== 💬 TELEGRAM COMMANDS ==================
@bot.message_handler(commands=['info'])
def cmd_info(m):
    txt = f"💰 **BALANCE**: `${current_balance:.2f}`\n\n**POSISI AKTIF:**\n"
    if not active_positions: txt += "_Tidak ada posisi_\n"
    for s, p in active_positions.items():
        txt += f"• {s} ({p['type']}) | Ent: {p['entry']:.4f}\n"
    bot.reply_to(m, txt, parse_mode='Markdown')

async def main():
    print("🚀 Sentinel Pro v4.0 Active. High Priority Scanner Running...")
    threading.Thread(target=lambda: app.run(host='0.0.0.0', port=5000, use_reloader=False), daemon=True).start()
    threading.Thread(target=lambda: bot.infinity_polling(), daemon=True).start()
    await global_market_scanner()

if __name__ == "__main__":
    asyncio.run(main())