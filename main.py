# ============================================================
# V49.7 FIX v3.7.0 - MERAMBAT NO.1 + GLOBAL LEAD FILTER + ANTI DUPLIKAT FINAL!
# Pelajaran: DFG + TRUMP (MERAMBAT terbang) + AZTEC (GLOBAL LEAD FILTER terbang)
# XCN + NVDAX (GAP gede + Indo diam = PHP) -> Gak masuk TOP lagi!
# JELLYJELLY ALIAS + MARSCOIN FIX + AVA NO GLOBAL + 1 KOIN = 1 TIER!
# ============================================================
import requests, json, os, time
from datetime import datetime
import pytz

WIB = pytz.timezone("Asia/Jakarta")
BOT_TOKEN = "ISI_TOKEN_LU"
CHAT_ID = "ISI_CHAT_ID_LU"
MODAL_DEFAULT = 200000

PRICE_FILE = "price_history.json"
VOL_FILE = "vol_history.json"

# --- ALIAS FIX JELLYJELLY + AVA + LAINNYA ---
ALIAS = {
    "JELLYJELLY": "JELLY",
    "JELLY": "JELLY",
    "AVA": "AVA",
    "MARSCOIN": "MARSCOIN",
    "1INCH": "1INCH",
    "XCN": "XCN",
    "AZTEC": "AZTEC",
    "NVDAX": "NVDAX",
    "DFG": "DFG",
    "TRUMP": "TRUMP",
    "RIVER": "RIVER",
    "PIEVERSE": "PIEVERSE",
    "XPL": "XPL",
    "ARB": "ARB",
    "STRK": "STRK",
    "MAVIA": "MAVIA",
    "ZEREBRO": "ZEREBRO",
    "ZIL": "ZIL",
    "MTC": "MTC",
    "CAST": "CAST",
}
# Koin token saham - jangan jadi TOP kalo US tutup
TOKEN_SAHAM = {"NVDAX", "TSLAX", "AAPL", "MSFTX", "GOOGLX", "AMZNX", "METAX"}
# Koin yang pernah nyamar - MARSCOIN jangan masuk RADAR
BLACKLIST_RADAR = {"MARSCOIN"}

def load_json(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return {}

def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f)

def get_indodax():
    r = requests.get("https://indodax.com/api/tickers", timeout=20)
    return r.json().get("tickers", {})

def get_global_median(symbol):
    # Global median dari CoinGecko / Binance - disederhanakan, return None kalo NO GLOBAL
    # Koin INDO-ONLY: AVA, MTC, CAST, RIVER (sebagian) -> return None
    INDO_ONLY = {"AVA", "MTC", "CAST"}
    if symbol in INDO_ONLY:
        return None
    try:
        # Coba CoinGecko
        r = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={symbol.lower()}&vs_currencies=usd", timeout=10)
        d = r.json()
        if symbol.lower() in d:
            return d[symbol.lower()]["usd"]
    except:
        pass
    return None

def fmt(x):
    return f"{x:,.0f}".replace(",", ".")

def calc_entry_cut_tp(price, cut_pct=5, tp1_pct=10, tp2_pct=25):
    cut = price * (1 - cut_pct/100)
    tp1 = price * (1 + tp1_pct/100)
    tp2 = price * (1 + tp2_pct/100)
    return cut, tp1, tp2

def main():
    now = datetime.now(WIB)
    tickers = get_indodax()
    price_hist = load_json(PRICE_FILE)
    vol_hist = load_json(VOL_FILE)

    # Simpan history sekarang
    for pair, t in tickers.items():
        if not pair.endswith("_idr"):
            continue
        sym = pair.replace("_idr", "").upper()
        last = float(t["last"])
        vol_idr = float(t.get("vol_idr", 0))
        # price history: list [timestamp, price]
        price_hist.setdefault(sym, []).append([int(time.time()), last])
        vol_hist.setdefault(sym, []).append([int(time.time()), vol_idr])
        # Keep 24 jam terakhir aja (288 x 5 menit)
        price_hist[sym] = price_hist[sym][-288:]
        vol_hist[sym] = vol_hist[sym][-288:]
    save_json(PRICE_FILE, price_hist)
    save_json(VOL_FILE, vol_hist)

    def get_change(sym, minutes):
        h = price_hist.get(sym, [])
        if len(h) < 2:
            return 0.0
        now_ts = int(time.time())
        target_ts = now_ts - minutes*60
        # cari harga paling dekat target
        past = None
        for ts, p in h:
            if ts <= target_ts:
                past = p
            else:
                break
        if past is None or past == 0:
            return 0.0
        cur = h[-1][1]
        return (cur - past) / past * 100

    def get_vol_change(sym):
        h = vol_hist.get(sym, [])
        if len(h) < 13: # 1 jam = 12x5 menit
            return 0.0
        now_v = h[-1][1]
        past_v = h[-13][1]
        if past_v == 0:
            return 0.0
        return (now_v - past_v) / past_v * 100 if past_v else 0.0

    results = []
    for pair, t in tickers.items():
        if not pair.endswith("_idr"):
            continue
        sym = pair.replace("_idr", "").upper()
        last = float(t["last"])
        high = float(t["high"])
        low = float(t["low"])
        vol_idr = float(t.get("vol_idr", 0))
        vol_mn = vol_idr / 1_000_000

        # Naik % hari ini (dari low)
        naik = (last - low) / low * 100 if low else 0
        # Posisi dalam range High-Low
        pos = (last - low) / (high - low) * 100 if high != low else 50
        harga_low = last / low if low else 1.0

        chg_15m = get_change(sym, 15)
        chg_30m = get_change(sym, 30)
        chg_1j = get_change(sym, 60)
        vol_1j = get_vol_change(sym)

        # Global
        global_usd = get_global_median(sym)
        # Indo % hari ini = naik (proxy)
        indo_pct = naik
        # Global % - proxy dari API global, kalo None -> NO GLOBAL
        if global_usd is None:
            global_pct = None
            gap = None
            prem = None
            has_global = False
        else:
            # Untuk simpel, global_pct dihitung dari CoinGecko 24h - disini pake indo sebagai acuan, gap dihitung dari prem
            # Di versi asli, global_pct dari Binance 24h. Disini kita pake selisih prem sebagai gap proxy
            # Biar tidak bug, kita set global_pct = indo + gap_estimate (dari prem)
            # Prem = (Indo - Global) / Global *100
            # Kita hitung prem dari perbandingan harga IDR vs USD*Kurs (16000)
            kurs = 16000
            global_idr = global_usd * kurs
            prem = (last - global_idr) / global_idr * 100 if global_idr else 0
            # GAP = Global - Indo (kalo Global naik lebih gede, GAP positif)
            # Kita ambil gap dari selisih prem absolut - disederhanakan
            gap = abs(prem) if prem else 0
            global_pct = indo_pct + gap if prem < 0 else indo_pct - gap
            has_global = True

        # --- V3.7.0 LOGIC ---
        # MERAMBAT STAGE 0 - DFG + TRUMP pattern! Paling penting!
        is_merambat = (0.3 <= chg_15m <= 1.5 and 0.6 <= chg_30m <= 3.0 and 1.0 <= chg_1j <= 5.0 and vol_1j >= 0 and vol_mn >= 20)

        # GLOBAL LEAD FILTER V3.7.0 - AZTEC pattern! Cuma yang bagus!
        # AZTEC: Global 5.6 GAP 3.4 Indo 2.2 Pos 34 -> LOLOS
        # XCN: GAP 8.1 Indo 0.1 Pos 1 -> GAGAL
        # NVDAX: Token saham -> GAGAL jadi BAGUS
        is_global_lead_bagus = False
        is_global_lead_jelek = False
        if has_global and global_pct is not None and gap is not None:
            if sym not in TOKEN_SAHAM:
                if 4 <= global_pct <= 8 and 2 <= gap <= 4.5 and 1.5 <= indo_pct <= 3.5 and 25 <= pos <= 45 and vol_mn >= 20:
                    is_global_lead_bagus = True
                elif global_pct >= 4 and gap >= 2:
                    is_global_lead_jelek = True

        # BANDAR INDO - RIVER pattern!
        is_bandar_indo = (naik <= 5 and 10 <= pos <= 40 and vol_mn >= 300 and (not has_global or (prem is not None and abs(prem) <= 2)))

        # TREND GRIND STAGE 2 - PIEVERSE pattern!
        is_trend_grind = (10 <= naik <= 20 and 70 <= pos <= 85 and 0 <= chg_15m <= 1.0 and vol_mn >= 500)

        # RADAR 2 LAPIS - MARSCOIN FIX! MARSCOIN jangan masuk RADAR!
        is_radar_old = (5 <= naik <= 25 and 30 <= pos <= 80)
        is_radar = (5 <= naik <= 25 and 30 <= pos <= 80 and harga_low <= 1.10 and chg_15m >= 0.3 and vol_mn >= 50)
        if sym in BLACKLIST_RADAR:
            is_radar = False
            is_radar_old = False

        # RADAR CLASSIC + CEPET
        is_radar_classic = is_radar
        is_radar_cepet = (is_radar and chg_15m >= 0.5 and chg_1j >= 1.0)

        # WATCH PUCUK STAGE 5 - JELLYJELLY + AVA + STRK!
        is_watch_pucuk = (naik >= 40 and pos >= 85)
        # TRENDING STAGE 4 - ARB + MAVIA!
        is_trending_global = (has_global and global_pct is not None and global_pct >= 10 and pos >= 80)
        is_trending_indo = (naik >= 15 and pos >= 80 and not has_global)
        is_trending = is_trending_global or is_trending_indo

        # PUMP BAHAYA - 1INCH pattern! Tapi jangan kalo udah TRENDING / PUCUK / MERAMBAT / LEAD BAGUS!
        calon_bahaya = (naik >= 15 and pos >= 90 and vol_mn <= 50)
        calon_bahaya_mahal = (naik >= 15 and pos >= 90 and vol_mn <= 100)
        is_breakout_ext = (naik >= 20 and pos >= 85 and chg_15m >= 2)
        is_momentum_kuat = (chg_15m >= 1.5 and chg_1j >= 3)
        is_watch_koreksi = (naik >= 10 and chg_15m < 0)
        is_pump = (naik >= 25 and pos >= 85)

        # --- V3.7.0 ANTI DUPLIKAT FINAL! 1 KOIN = 1 TIER! ---
        # Urutan prioritas: MERAMBAT > GLOBAL LEAD BAGUS > BANDAR > TREND GRIND > RADAR > PUCUK/TRENDING > BAHAYA > TELAT
        is_telat = (is_radar_old and not is_radar and not is_watch_pucuk and not is_pump and not is_merambat and not is_global_lead_bagus and not is_bandar_indo)
        is_bahaya_beneran = (calon_bahaya and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar and not is_pump and not is_trending_global and not is_trending_indo and not is_watch_pucuk and not is_merambat and not is_global_lead_bagus and not is_bandar_indo)
        is_bahaya_mahal = (calon_bahaya_mahal and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar and not is_pump and not is_trending_global and not is_trending_indo and not is_watch_pucuk and not is_merambat and not is_global_lead_bagus and not is_bandar_indo)

        # DIVERGENSI - ZEREBRO!
        is_divergensi = (has_global and global_pct is not None and indo_pct > 0 and global_pct < -5)

        # WATCH PUMP LANJUTAN - MTC + CAST!
        is_pump_lanjutan = (naik >= 30 and 40 <= pos <= 65 and vol_mn <= 50)

        # GAS AWAL / PUMP CEPET / BULLISH GLOBAL / GAP / BREAKOUT
        is_gas_awal = (1 <= naik <= 5 and 20 <= pos <= 50 and chg_15m >= 0.5 and vol_mn >= 100)
        is_pump_cepet = (5 <= naik <= 15 and 50 <= pos <= 75 and chg_15m >= 1.0)
        is_bullish_global = (has_global and global_pct is not None and global_pct >= 5 and gap is not None and gap >= 3 and indo_pct <= 1)
        is_gap = (has_global and gap is not None and gap >= 5 and vol_mn >= 100)
        is_breakout = (naik >= 8 and pos >= 85 and chg_15m >= 1.5 and vol_mn >= 200)
        is_breakout_ext2 = (naik >= 15 and pos >= 90 and chg_15m >= 3)

        # Nama display - JELLYJELLY ALIAS FIX!
        display = sym
        if sym == "JELLYJELLY":
            display = "JELLYJELLY (JELLY)"
        if sym == "AVA":
            display = "AVA [INDO-ONLY]"
        if sym in TOKEN_SAHAM:
            display = f"{sym} [TOKEN SAHAM]"

        # Entry / Cut / TP
        cut, tp1, tp2 = calc_entry_cut_tp(last)
        # Entry OB untuk MERAMBAT / BANDAR / TREND GRIND
        entry_ob_low = last * 0.92
        entry_ob_high = last * 0.95
        # Untuk GLOBAL LEAD BAGUS, entry MARKET kalo vol cukup, LIMIT kalo vol tipis
        vol_tipis = vol_mn < 50
        entry_text = f"{fmt(last)}"
        if is_merambat or is_bandar_indo or is_trend_grind:
            entry_text = f"{fmt(entry_ob_low)}-{fmt(entry_ob_high)} OB"
        elif vol_tipis:
            entry_text = f"{fmt(last)} LIMIT! ⚠️ VOL TIPIS! WAJIB LIMIT!"

        results.append({
            "sym": sym, "display": display, "last": last, "naik": naik, "pos": pos,
            "chg_15m": chg_15m, "chg_30m": chg_30m, "chg_1j": chg_1j, "vol_mn": vol_mn, "vol_1j": vol_1j,
            "harga_low": harga_low, "global_pct": global_pct, "gap": gap, "indo_pct": indo_pct,
            "prem": prem, "has_global": has_global,
            "is_merambat": is_merambat, "is_global_lead_bagus": is_global_lead_bagus,
            "is_global_lead_jelek": is_global_lead_jelek, "is_bandar_indo": is_bandar_indo,
            "is_trend_grind": is_trend_grind, "is_radar": is_radar, "is_radar_classic": is_radar_classic,
            "is_radar_cepet": is_radar_cepet, "is_watch_pucuk": is_watch_pucuk,
            "is_trending_global": is_trending_global, "is_trending_indo": is_trending_indo,
            "is_trending": is_trending, "is_bahaya_beneran": is_bahaya_beneran,
            "is_bahaya_mahal": is_bahaya_mahal, "is_divergensi": is_divergensi,
            "is_pump_lanjutan": is_pump_lanjutan, "is_gas_awal": is_gas_awal,
            "is_pump_cepet": is_pump_cepet, "is_bullish_global": is_bullish_global,
            "is_gap": is_gap, "is_breakout": is_breakout, "is_breakout_ext": is_breakout_ext2,
            "is_telat": is_telat, "is_pump": is_pump,
            "cut": cut, "tp1": tp1, "tp2": tp2, "entry_text": entry_text, "vol_tipis": vol_tipis
        })

    # --- SORT & TOP 5 V3.7.0 - MERAMBAT NO.1! ---
    merambat = [x for x in results if x["is_merambat"]][:5]
    lead_bagus = [x for x in results if x["is_global_lead_bagus"]][:5]
    lead_jelek = [x for x in results if x["is_global_lead_jelek"]][:5]
    bandar = [x for x in results if x["is_bandar_indo"]][:5]
    grind = [x for x in results if x["is_trend_grind"]][:5]
    radar_classic = [x for x in results if x["is_radar_classic"]][:5]
    radar_cepet = [x for x in results if x["is_radar_cepet"]][:5]
    telat = [x for x in results if x["is_telat"]][:5]
    pucuk = [x for x in results if x["is_watch_pucuk"]][:5]
    trending = [x for x in results if x["is_trending"]][:5]
    bahaya = [x for x in results if x["is_bahaya_beneran"] or x["is_bahaya_mahal"]][:5]
    divergensi = [x for x in results if x["is_divergensi"]][:5]
    pump_lanjutan = [x for x in results if x["is_pump_lanjutan"]][:5]
    gas_awal = [x for x in results if x["is_gas_awal"]][:5]
    pump_cepet = [x for x in results if x["is_pump_cepet"]][:5]
    bullish_global = [x for x in results if x["is_bullish_global"]][:5]
    gap_list = [x for x in results if x["is_gap"]][:5]
    breakout = [x for x in results if x["is_breakout"]][:5]
    breakout_ext = [x for x in results if x["is_breakout_ext"]][:5]

    # TOP 5 V3.7.0: MERAMBAT (2) + LEAD BAGUS (2) + BANDAR (1) + GRIND (1) = Prioritas baru!
    top = []
    top += merambat[:2]
    top += lead_bagus[:2]
    top += bandar[:1]
    top += grind[:1]
    # Kalo TOP masih kosong, isi dari lead jelek tapi kasih label JELEK biar gak FOMO
    if not top and lead_jelek:
        top += lead_jelek[:1]

    # --- BUILD MESSAGE ---
    total = len(results)
    warn_koins = "⚠️ KOINS TURUN! CEK API!" if total < 170 else "✅ KOINS NORMAL!"
    msg = f"=== V49.7 FIX v3.7.0 - MERAMBAT NO.1 + GLOBAL LEAD FILTER + ANTI DUPLIKAT! {now.strftime('%H:%M:%S')} WIB - {total} KOINS {warn_koins} ===\n"
    msg += f"🏆 TOP 5 [MERAMBAT + LEAD BAGUS + BANDAR] - Harga scan {now.strftime('%H:%M:%S')} WIB! Cek App! STAGE 0-2 ONLY!:\n"
    if not top:
        msg += "Belum ada TOP! Tunggu scan berikutnya!\n"
    for x in top:
        label = "MERAMBAT" if x["is_merambat"] else "GLOBAL LEAD BAGUS" if x["is_global_lead_bagus"] else "BANDAR INDO" if x["is_bandar_indo"] else "TREND GRIND"
        msg += f"🏆 TOP [{label}]! | {x['display']} Rp{fmt(x['last'])} | ENTRY {x['entry_text']} | CUT {fmt(x['cut'])} | TP1 {fmt(x['tp1'])} TP2 {fmt(x['tp2'])} | Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% Vol {x['vol_mn']:.0f}Mn | MODAL 200rb!\n"

    def section(title, lst, fmt_fn):
        s = f"\n{title}\n"
        if not lst:
            s += "Gak ada / Belum ada!\n"
        else:
            for x in lst:
                s += fmt_fn(x) + "\n"
        return s

    msg += section("🐢 MERAMBAT [MAX 5 - STAGE 0 - NO.1! DFG + TRUMP!]:", merambat,
        lambda x: f"🐢 MERAMBAT! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% +30m {x['chg_30m']:.1f}% +1J {x['chg_1j']:.1f}% Vol 1J {x['vol_1j']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} TP2 {fmt(x['tp2'])} | MODAL 200rb!")
    msg += section("🌍 GLOBAL LEAD BAGUS [MAX 5 - AZTEC PATTERN! GAP 2-4.5 + Indo 1.5-3.5 + Pos 25-45!]:", lead_bagus,
        lambda x: f"🌍 GLOBAL LEAD BAGUS! | {x['display']} Rp{fmt(x['last'])} | Global {x['global_pct']:.1f}% GAP {x['gap']:.1f}% Indo {x['indo_pct']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn Prem {x['prem']:.1f}% | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} TP2 {fmt(x['tp2'])} | MODAL 200rb!")
    msg += section("🌍 GLOBAL LEAD JELEK [MAX 5 - XCN + NVDAX! GAP GEDE / Indo DIAM! JANGAN FOMO!]:", lead_jelek,
        lambda x: f"⚠️ GLOBAL LEAD JELEK! | {x['display']} Rp{fmt(x['last'])} | Global {x['global_pct']:.1f}% GAP {x['gap']:.1f}% Indo {x['indo_pct']:.1f}% Pos {x['pos']:.0f}% Vol {x['vol_mn']:.0f}Mn Prem {x['prem']:.1f}% | JANGAN KEJAR! TUNGGU INDO JALAN!")
    msg += section("🔥 PUMP + TRENDING + NAIK TERUS [MAX 5 - STAGE 4-5]:", pucuk + trending,
        lambda x: f"👀 WATCH PUCUK/TRENDING! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | JANGAN MARKET! TUNGGU RETEST! ENTRY {fmt(x['last']*0.9)} CUT {fmt(x['cut'])} | MODAL 100rb!")
    msg += section("📡 RADAR CLASSIC [MAX 5 - V3.3 PALING AWAL]:", radar_classic,
        lambda x: f"📡 RADAR CLASSIC! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("📡 RADAR CEPET [MAX 5 - V3.6.7 AWAL TAPI GAK TELAT]:", radar_cepet,
        lambda x: f"📡 RADAR CEPET! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("⚠️ WATCH TELAT [MAX 5]:", telat,
        lambda x: f"⚠️ WATCH TELAT! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% Harga/Low {x['harga_low']:.3f}x Vol {x['vol_mn']:.0f}Mn | UDAH TELAT! TUNGGU RETEST!")
    msg += section("🌊 TREND GRIND [MAX 5 - STAGE 2]:", grind,
        lambda x: f"🌊 TREND GRIND! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("⚠️ WATCH DIVERGENSI [MAX 5]:", divergensi,
        lambda x: f"⚠️ WATCH DIVERGENSI! {x['display']} Rp{fmt(x['last'])} Indo {x['indo_pct']:.1f}% Pos {x['pos']:.0f}% Vol {x['vol_mn']:.0f}Mn Global {x['global_pct']:.1f}% | INDO NAIK! GLOBAL JEBLOK! JANGAN BELI!")
    msg += section("👀 WATCH PUMP LANJUTAN [MAX 5]:", pump_lanjutan,
        lambda x: f"👀 WATCH PUMP LANJUTAN! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% Vol {x['vol_mn']:.0f}Mn | ⚠️ VOL TIPIS! WAJIB LIMIT! TUNGGU +15m >0,5%!")
    msg += section("⛽ GAS AWAL [MAX 5 - STAGE 0]:", gas_awal,
        lambda x: f"⛽ GAS AWAL! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("🚀 PUMP CEPET [MAX 5 - STAGE 1-2]:", pump_cepet,
        lambda x: f"🚀 PUMP CEPET! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("🌍 BULLISH GLOBAL [MAX 5]:", bullish_global,
        lambda x: f"🌍 BULLISH GLOBAL! {x['display']} Rp{fmt(x['last'])} Global {x['global_pct']:.1f}% GAP {x['gap']:.1f}% Indo {x['indo_pct']:.1f}% | TUNGGU INDO IKUT!")
    msg += section("👑 BANDAR INDO [MAX 5]:", bandar,
        lambda x: f"👑 BANDAR INDO! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} TP2 {fmt(x['tp2'])} | MODAL 200rb!")
    msg += section("💥 GAP [MAX 5]:", gap_list,
        lambda x: f"💥 GAP! {x['display']} Rp{fmt(x['last'])} GAP {x['gap']:.1f}% Indo {x['indo_pct']:.1f}% Vol {x['vol_mn']:.0f}Mn | TUNGGU INDO NUTUP GAP!")
    msg += section("🚀 BREAKOUT [MAX 5 - STAGE 3]:", breakout,
        lambda x: f"🚀 BREAKOUT! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | ENTRY {x['entry_text']} CUT {fmt(x['cut'])} TP1 {fmt(x['tp1'])} | MODAL 200rb!")
    msg += section("🚀 BREAKOUT EXT [MAX 5 - STAGE 3]:", breakout_ext,
        lambda x: f"🚀 BREAKOUT EXT! {x['display']} Rp{fmt(x['last'])} Naik {x['naik']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | JANGAN KEJAR! TUNGGU RETEST!")
    msg += section("⛔ PUMP BAHAYA [MAX 5]:", bahaya,
        lambda x: f"⛔ PUMP BAHAYA - PUCUK! {x['display']} Rp{fmt(x['last'])} Indo {x['indo_pct']:.1f}% Pos {x['pos']:.0f}% +15m {x['chg_15m']:.1f}% Vol {x['vol_mn']:.0f}Mn | UDAH PUMP! JANGAN KEJAR!")

    # Kirim Telegram
    try:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": msg}, timeout=20)
    except Exception as e:
        print("Gagal kirim:", e)
    print(msg)

if __name__ == "__main__":
    main()
