# Quant Whale UL

Kumpulan bot trading kripto berbasis Python yang memantau market futures/spot secara real-time, mendeteksi sinyal akumulasi/distribusi ala "whale" (bandar) lewat kombinasi RSI, rasio volume, dan lonjakan volume, lalu mengirim notifikasi ke Telegram plus menampilkan dashboard web sederhana.

Repo ini berisi dua bot yang berdiri sendiri-sendiri (bukan satu sistem terintegrasi):

1. **`BNC X MEXC/binance x mexc.py`** — Scanner multi-koin di Binance Futures dengan auto-entry simulasi (paper trading) dan dashboard web.
2. **`ONLY BTC/btc only.py`** — Bot sederhana khusus BTC/USDT di MEXC Spot yang mengirim alert Telegram saat harga menyentuh Bollinger Band bawah.

## Fitur Utama

### 1. BNC X MEXC (Binance Futures Scanner)
- Memindai hingga 150 pasangan `*/USDT` di Binance Futures setiap 45 detik menggunakan `ccxt`.
- **Intelligence Engine** menghitung untuk tiap koin:
  - **RSI (14)** untuk kondisi oversold/overbought.
  - **MPI (Market Power Index)** — rasio volume candle hijau vs merah, sebagai proksi tekanan beli/jual "whale".
  - **Volume Spike** — rasio volume candle terakhir terhadap rata-rata 20 candle.
- Sinyal diklasifikasikan jadi **ACCUMULATION/BUY**, **DISTRIBUTION/SELL**, atau **NEUTRAL**, dengan grade `A+ (PERFECT)`, `B (GOOD)`, atau `C (LOW)`.
- **Auto-entry simulasi**: jika grade `A+` dan slot posisi masih tersedia (maks. 5 posisi aktif), bot otomatis membuka posisi paper trading dengan:
  - Margin 10% dari saldo per trade, leverage 20x.
  - Multi take-profit (TP1/TP2/TP3) dan stop-loss otomatis.
- Notifikasi sinyal dikirim ke Telegram (format alert dengan tombol "View Chart" ke Binance).
- Command Telegram `/info` untuk cek saldo dan posisi aktif.
- Dashboard web (Flask, endpoint `/` dan `/api/intel`) menampilkan saldo, posisi aktif, dan daftar peluang (opportunities) secara live.
- Saldo simulasi awal: `$200` (dapat diubah lewat variabel `RESET_BALANCE`).

> Catatan: modul ini adalah **simulasi/paper trading** — tidak melakukan eksekusi order sungguhan ke exchange (tidak ada API key trading, hanya membaca data market publik).

### 2. ONLY BTC (BTC Bollinger Band Alert)
- Memantau `BTC/USDT` di MEXC Spot setiap 30 detik lewat `ccxt`.
- Menghitung Simple Moving Average (SMA) dan Bollinger Band bawah (default panjang 50, multiplier 2.0) dari candle 1 menit.
- Mengirim alert Telegram saat harga low candle terbaru menyentuh atau menembus lower band (indikasi potensi area akumulasi/wick pemburuan likuiditas).
- Dilengkapi dashboard web sederhana (`templates/index.html`), meski logika utamanya berjalan sebagai script polling di terminal.

## Tech Stack

- Python 3
- [`ccxt`](https://github.com/ccxt/ccxt) — koneksi ke exchange (Binance, MEXC)
- `pandas` — pengolahan data OHLCV & indikator
- `pyTelegramBotAPI` (`telebot`) — bot & notifikasi Telegram
- `Flask` — dashboard web
- `python-dotenv` — load konfigurasi dari file `.env`
- `asyncio` / `threading` — menjalankan scanner, server web, dan polling Telegram secara bersamaan

## Instalasi

```bash
git clone https://github.com/Dhiyaahaq33/quant-whale-ul.git
cd quant-whale-ul
pip install ccxt pandas pyTelegramBotAPI flask python-dotenv
```

> Repo ini belum menyertakan file `requirements.txt`, jadi install manual paket di atas.

## Konfigurasi

### BNC X MEXC
Bot ini membaca kredensial dari file `DATA.env` di dalam folder `BNC X MEXC/` (file ini **tidak boleh di-commit**, sudah di-ignore lewat `.gitignore`). Buat file tersebut dengan isi:

```env
TOKEN_BNCMEXC=your_telegram_bot_token_here
CHAT_ID=your_telegram_chat_id_here
```

Lalu jalankan:

```bash
cd "BNC X MEXC"
python "binance x mexc.py"
```

Dashboard web akan aktif di `http://localhost:5000`.

### ONLY BTC
Script ini **saat ini menyimpan token Telegram bot dan chat ID langsung di dalam kode** (`TELEGRAM_TOKEN` dan `CHAT_ID` di `btc only.py`). Sebelum menjalankan atau membagikan repo ini, ganti nilai tersebut dengan token/chat ID milikmu sendiri (jangan gunakan nilai yang sudah ada — sebaiknya migrasikan juga ke file `.env`/`DATA.env` seperti modul lainnya agar tidak ter-expose di source code).

```bash
cd "ONLY BTC"
python "btc only.py"
```

## Struktur Folder

```
quant-whale-ul/
├── BNC X MEXC/
│   ├── binance x mexc.py      # Scanner multi-koin Binance Futures + auto-entry simulasi + dashboard
│   └── templates/              # Halaman dashboard web (index.html, 1index.html)
├── ONLY BTC/
│   ├── btc only.py             # Bot alert Bollinger Band untuk BTC/USDT di MEXC Spot
│   └── templates/              # Halaman dashboard web
├── LICENSE                     # MIT License
└── .gitignore
```

## Disclaimer Risiko

Project ini dibuat untuk tujuan riset dan edukasi analisis pasar kripto (indikator teknikal & deteksi tekanan volume). Modul `BNC X MEXC` hanya melakukan simulasi posisi (paper trading), bukan eksekusi order nyata. Trading kripto/futures memiliki risiko kerugian yang sangat tinggi, termasuk risiko likuidasi pada leverage tinggi. Sinyal dan grade yang dihasilkan bot **bukan nasihat keuangan** — gunakan dengan pemahaman risiko penuh dan lakukan riset/verifikasi mandiri sebelum mengambil keputusan trading dengan dana sungguhan.
