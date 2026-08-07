# Quant Whale UL — Pemburu Jejak Paus di Pasar Kripto

Nama proyek asli: **QUANT WHALE UL**

## Apa Ini?

Ini adalah kumpulan bot trading kripto otomatis yang mencoba "mengendus" pergerakan whale (pemain besar) lewat kombinasi indikator RSI, rasio volume beli/jual, dan lonjakan volume. Folder ini berisi dua bot yang terpisah, dengan gaya dan tujuan yang berbeda meski satu tema besar:

1. **BNC X MEXC** — bot scanner + auto-trader futures Binance yang memantau ratusan pair `/USDT` sekaligus, memberi grade sinyal (dari C sampai A+), lalu otomatis membuka posisi paper-trading kalau sinyalnya "sempurna". Ada dashboard web (Flask) dan notifikasi Telegram.
2. **ONLY BTC** — bot yang jauh lebih sederhana, hanya fokus memantau BTC/USDT di MEXC (spot). Tugasnya cuma satu: kirim notifikasi Telegram kalau harga BTC menyentuh Lower Bollinger Band (tanda potensi area oversold/wick pemburu likuiditas).

Tidak ditemukan README lama di mana pun dalam folder ini atau di sistem — dokumen ini dibuat dari nol berdasarkan hasil membaca langsung kode sumbernya.

## Fitur Utama

### BNC X MEXC (`binance x mexc.py`)
- Scan otomatis sampai 150 pair futures Binance USDT setiap 45 detik.
- Analisis "Intelligence Engine": RSI 14, MPI (Market Power Index = rasio volume candle hijau vs merah), dan deteksi lonjakan volume (volume spike).
- Sistem grading sinyal: C (LOW), B (GOOD), A+ (PERFECT) — auto-entry (paper trading) hanya dijalankan kalau grade A+.
- Simulasi saldo (paper trading) mulai dari $200, margin 10% per trade, leverage 20x, maksimal 5 posisi aktif bersamaan.
- Kalkulasi otomatis TP1/TP2/TP3 dan Stop Loss untuk tiap entry.
- Notifikasi Telegram lengkap dengan tombol "View Chart" langsung ke Binance Futures.
- Dashboard web lokal (Flask, port 5000) yang menampilkan saldo, posisi aktif, dan daftar peluang market secara real-time (`templates/index.html`, judul dashboard "CAHYO PUNYA").
- Command Telegram `/info` untuk cek saldo & posisi aktif langsung dari chat.
- Ada file `journal_bb_maker.csv` — sepertinya jurnal/log hasil trading dari eksperimen strategi Bollinger Band sebelumnya.

### ONLY BTC (`btc only.py`)
- Fokus tunggal: pantau BTC/USDT di MEXC (spot), timeframe 1 menit.
- Hitung Bollinger Band manual (SMA 50, deviasi 2.0) dari harga close.
- Kalau harga low candle menyentuh atau menembus Lower Band, langsung kirim alert Telegram.
- Tidak ada dashboard web aktif dan tidak ada auto-trading — murni bot notifikasi/alert sederhana.
- Skrip berjalan sebagai loop tak terbatas dengan jeda 30 detik antar pengecekan.

## Teknologi yang Dipakai

- **Python 3.11** (sudah terpasang di laptop ini: `C:\Users\izayy\AppData\Local\Programs\Python\Python311`)
- **ccxt** — koneksi ke exchange Binance & MEXC (data harga, order book, dsb.)
- **pandas** — olah data OHLCV untuk hitung RSI, MPI, volume spike (dipakai di BNC X MEXC)
- **python-dotenv** — memuat konfigurasi rahasia dari file `DATA.env`
- **Flask** — dashboard web ringan (khusus BNC X MEXC)
- **pyTelegramBotAPI (telebot)** — kirim notifikasi & terima command dari Telegram
- **urllib3** — dipakai untuk mematikan warning SSL saat koneksi ke exchange
- HTML/CSS/JS sederhana (vanilla, tanpa framework) untuk tampilan dashboard
- Git untuk version control (repo sudah ada `.git` dan `.gitignore`)

## Cara Instalasi

1. Pastikan Python 3.11 dipakai (bukan Python 3.14 yang juga ada di laptop ini), karena beberapa versi library kripto lebih stabil di 3.11:
   ```powershell
   py -3.11 --version
   ```
2. (Opsional tapi disarankan) buat virtual environment terpisah di masing-masing subfolder agar tidak bentrok dependency antar bot:
   ```powershell
   cd "D:\BOT\MONEY\QUANT WHALE UL\BNC X MEXC"
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install semua library yang dibutuhkan (tidak ada `requirements.txt` di folder ini, jadi install manual):
   ```powershell
   pip install ccxt pandas python-dotenv flask pyTelegramBotAPI urllib3
   ```
4. Ulangi langkah 2–3 untuk folder `ONLY BTC` (butuh `ccxt` dan `pyTelegramBotAPI` saja, tidak butuh pandas/flask karena tidak dipakai).
5. Git sudah terpasang (v2.54.0) sehingga `.gitignore` yang sudah ada di root akan otomatis mengabaikan file sensitif seperti `DATA.env` saat commit baru — cukup pastikan tidak pakai `git add -f` pada file tersebut.

## Cara Menjalankan

**BNC X MEXC:**
```powershell
cd "D:\BOT\MONEY\QUANT WHALE UL\BNC X MEXC"
python "binance x mexc.py"
```
Setelah jalan, dashboard bisa dibuka di browser: `http://localhost:5000`. Bot Telegram akan otomatis mulai polling di background, dan scanner market jalan tiap 45 detik.

**ONLY BTC:**
```powershell
cd "D:\BOT\MONEY\QUANT WHALE UL\ONLY BTC"
python "btc only.py"
```
Bot ini langsung jalan sebagai loop di terminal, tidak ada dashboard web. Cukup biarkan terminal terbuka, notifikasi akan masuk ke Telegram saat syarat terpenuhi.

Untuk menghentikan kedua bot, tekan `Ctrl+C` di terminal masing-masing.

## Catatan Penting

- **Ada file kredensial di kedua subfolder**: `DATA.env` di `BNC X MEXC` dan di `ONLY BTC` berisi token Telegram bot, chat ID, dan password web untuk beberapa bot (bukan cuma proyek ini — sepertinya file `DATA.env` ini dipakai bersama untuk banyak bot lain juga, seperti "Crypto High", "Statistical Arbitrage Scanner", dsb.). **Jangan pernah tampilkan isi file ini di tempat publik atau commit ke repository Git publik.** File ini sudah dimasukkan ke `.gitignore`, jadi seharusnya aman selama tidak ada yang memaksa `git add -f`.
- **Temuan penting**: file `ONLY BTC/btc only.py` menyimpan **token Telegram dan Chat ID langsung di dalam kode (hardcoded)**, bukan lewat `DATA.env`. File ini sudah pernah ter-commit ke Git (terlihat di riwayat commit repo). Ini artinya token tersebut kemungkinan sudah "bocor" di riwayat Git meskipun repo private sekalipun. **Sangat disarankan**: segera revoke/reset token bot Telegram tersebut lewat BotFather, lalu pindahkan token ke `DATA.env` seperti pada bot `BNC X MEXC`, dan jangan pernah commit token secara langsung di kode lagi.
- Bot **BNC X MEXC** saat ini menjalankan **paper trading (simulasi)**, bukan eksekusi order sungguhan ke akun exchange — cocok untuk uji strategi dulu sebelum dipakai dengan uang asli.
- Karena scanner memakai `except: continue` / `except: pass` yang menelan semua jenis error tanpa dicatat, kalau bot terasa "diam" atau tidak memberi sinyal, kemungkinan ada error tersembunyi (misalnya rate limit dari Binance) yang tidak terlihat di log.
- Jangan bagikan file `journal_bb_maker.csv` sembarangan kalau berisi data trading historis yang dianggap privat/strategis.

## Kebutuhan API LLM

- **Butuh API LLM?** Tidak — kedua bot murni berbasis indikator teknikal numerik (RSI, MPI, Bollinger Band, volume spike) dan aturan if-else untuk grading sinyal. Tidak ada teks bebas yang perlu diringkas, diklasifikasi, atau dipahami secara bahasa alami.
- **Bisa pakai API Claude (Anthropic)?** Tidak relevan — proyek ini tidak memproses bahasa alami / tidak butuh LLM sama sekali.

## Instalasi & Eksekusi Offline

- **Bisa instalasi offline?** Sebagian — instalasi pertama kali **wajib online** karena `pip install ccxt pandas python-dotenv flask pyTelegramBotAPI urllib3` narik semua package langsung dari PyPI. Setelah semua package berhasil terunduh sekali (baik di dalam virtual environment maupun di pip cache global bawaan Python), instalasi ulang di komputer yang sama (misal bikin ulang `.venv`) bisa dilakukan offline dari cache lokal pip (`pip install --no-index --find-links <cache>`), tapi instalasi bersih di mesin baru tetap butuh internet.
- **Bisa dijalankan offline (setelah terinstall)?** Tidak — kedua bot butuh koneksi internet aktif terus-menerus untuk berfungsi. `BNC X MEXC` memanggil API Binance Futures & MEXC lewat `ccxt` tiap 45 detik untuk data OHLCV real-time, dan mengirim notifikasi lewat Telegram Bot API. `ONLY BTC` juga terus memanggil API MEXC tiap 30 detik dan Telegram API untuk alert. Dashboard Flask di `BNC X MEXC` memang jalan lokal di `localhost:5000`, tapi datanya kosong/berhenti kalau tidak ada koneksi ke exchange. Tanpa internet, kedua bot tidak bisa mengambil harga maupun mengirim notifikasi.
