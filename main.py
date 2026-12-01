# V49.19 - FINAL FREEZE! NO MORE VERSION! V49.18 + 8 FIX: ROUNDING + FLAT + DUPLIKAT + STALE!
# FIX: fmt_price ( <10=3des, <100=2des, <1000=1des ) + BREAKOUT KECIL +15m>0 + WATCH/INDO PUMP SKIP KALO BREAKOUT/GLOBAL LEAD + BANDAR INDO Vol1J>=0.5% + GLOBAL LEAD SKIP BREAKOUT!
# GLOBAL LEAD = LISTA + SAHARA + MYRO! BREAKOUT 3 UKURAN! TIER 0 GAP 3,5%+! CJL BLACKLIST! FREEZE!
import requests
import os
import json
import time
from datetime import datetime
import pytz
TELE_TOKEN = os.getenv('TELE_TOKEN')
TELE_CHAT_ID = os.getenv('TELE_CHAT_ID')
if not TELE_CHAT_ID:
    TELE_CHAT_ID = os.getenv('CHAT_ID')
WIB = pytz.timezone('Asia/Jakarta')
HOLD_LIST = {
 'btc_idr','uai_idr','qnt_idr',
 'myx_idr','birb_idr','aih_idr',
 'mct_idr','onl_idr','home_idr'
}
BLACKLIST = {
 'usdt_idr','usdc_idr','dai_idr',
 'busd_idr','usde_idr','paxg_idr',
 'xaut_idr','xaus_idr','eurc_idr',
 'usdp_idr','tusd_idr','gusd_idr',
 'usdd_idr','wbtc_idr','weth_idr',
 'weur_idr','btc_idr','eth_idr',
 'bnb_idr','sol_idr','xrp_idr',
 'ada_idr','doge_idr','trx_idr',
 'dot_idr','matic_idr','avax_idr',
 'link_idr','ltc_idr','bch_idr',
 'etc_idr','xlm_idr','uni_idr',
 'luna_idr','lunc_idr','ftt_idr',
 'ustc_idr','luna2_idr','btt_idr',
 'bttc_idr','dgb_idr','qtum_idr',
 'waves_idr','zrx_idr','omg_idr',
 'bat_idr','ont_idr','iost_idr',
 'sc_idr','zcash_idr','dash_idr',
 'xem_idr','bcd_idr','bcha_idr',
 'shib_idr','pepe_idr','floki_idr',
 'bonk_idr','wif_idr','ern_idr',
 'ondo_idr','hot_idr','sui_idr',
 'neorpnew_idr','bome_idr','nom_idr',
 'mpro_idr','amp_idr','unmd_idr',
 'kdag_idr','bsv_idr','vet_idr',
 'fil_idr','eos_idr','xtz_idr',
 'neo_idr','aave_idr','comp_idr',
 'mkr_idr','snx_idr','yfi_idr',
 'mana_idr','axs_idr','slp_idr',
 'chz_idr','flow_idr','icp_idr',
 'near_idr','egld_idr','hbar_idr',
 'algo_idr','ftm_idr','one_idr',
 'klay_idr','celo_idr','rvn_idr',
 'ena_idr','hype_idr','pengu_idr',
 'fanc_idr','mog_idr','edena_idr',
 'msftx_idr','cjl_idr',
}
VOL_FILE = "vol_history.json"
PRICE_FILE = "price_history.json"
OI_FILE = "oi_history.json"
HEADERS = {
 "User-Agent": "Mozilla/5.0",
 "Accept": "application/json",
 "Accept-Language": "en-US,en;q=0.9",
}
# V49.19 - fmt_price! Harga kecil pake desimal! Biar TAG ENTRY != CUT!
def fmt_p(v):
    try:
        v = float(v)
    except:
        return "0"
    if v < 10:
        return f"{v:.3f}"
    if v < 100:
        return f"{v:.2f}"
    if v < 1000:
        return f"{v:.1f}"
    return f"{v:.0f}"
def load_json(f):
    if os.path.exists(f):
        try:
            d = json.load(open(f))
            if isinstance(d, dict):
                return d
            return {}
        except Exception as e:
            print(f"ERR LOAD {f}: {e}")
            return {}
    return {}
def save_json(f, d):
    try:
        json.dump(d, open(f, "w"))
    except Exception as e:
        print(f"ERR SAVE {f}: {e}")
def safe_json(url, timeout=6):
    try:
        r = requests.get(
         url, timeout=timeout,
         headers=HEADERS
        )
        txt = r.text.strip()
        if not txt.startswith("{"):
            print(f"ERR NONJSON {url[:40]}: {txt[:80]}")
            return None
        return json.loads(txt)
    except Exception as e:
        print(f"ERR FETCH {url[:40]}: {e}")
        return None
def get_closest(hist, now_ts, age_t):
    best = None
    bd = 999999
    if not isinstance(hist, list):
        return None
    for e in hist:
        if not isinstance(e, dict):
            continue
        age = now_ts - e.get("ts", 0)
        diff = abs(age - age_t)
        if diff < bd:
            bd = diff
            best = e
    if best is None:
        return None
    if bd > age_t * 0.5:
        return None
    return best
def get_vol_6h(hist, now_ts):
    best = None
    bd = 999999
    if not isinstance(hist, list):
        return None
    for e in hist:
        if not isinstance(e, dict):
            continue
        age = now_ts - e.get("ts", 0)
        if 5*3600 <= age <= 7*3600:
            diff = abs(age - 6*3600)
            if diff < bd:
                bd = diff
                best = e.get("vol", 0)
    return best
def send_tele(msg):
    print(msg)
    msg = msg[:3800]
    try:
        requests.post(
         f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage",
         json={"chat_id": TELE_CHAT_ID, "text": msg},
         timeout=20
        )
    except Exception as e:
        print(f"ERR TELE: {e}")
def get_tickers():
    try:
        j = safe_json(
         "https://indodax.com/api/tickers",
         timeout=15
        )
        if not j:
            return []
        r = j.get('tickers', {})
        if not isinstance(r, dict):
            return []
    except Exception as e:
        print(f"ERR TICKERS: {e}")
        return []
    out = []
    for pair, d in r.items():
        if not pair.endswith('_idr'):
            continue
        if pair in BLACKLIST:
            continue
        if pair in HOLD_LIST:
            continue
        try:
            vol = float(d.get('vol_idr', 0))
            if vol < 15_000_000:
                continue
            last = float(d.get('last', 0))
            low = float(d.get('low', 0))
            high = float(d.get('high', 0))
        except Exception as e:
            print(f"ERR PARSE {pair}: {e}")
            continue
        if last == 0 or low == 0:
            continue
        if high == low:
            continue
        pos = (last - low) / (high - low) * 100
        naik = (last - low) / low * 100
        out.append({
         'pair': pair,
         'sym': pair.replace('_idr', '').upper(),
         'last': last, 'low': low,
         'high': high, 'vol': vol,
         'pos': pos, 'naik': naik
        })
    return out
def get_global():
    g = {}
    src = {}
    gp_usd = {}
    has_global = set()
    def upd(sym, val, name, usd=None):
        try:
            val = float(val)
        except:
            return
        if val > 100 or val < -50:
            return
        key = str(sym).lower() + '_idr'
        has_global.add(key)
        if val > g.get(key, -100):
            g[key] = val
            src[key] = name
        if usd is not None:
            try:
                gp_usd[key] = float(usd)
            except:
                pass
    bybit_ok = False
    for base in [
     "https://api.bybit.com",
     "https://api.bytick.com",
    ]:
        j = safe_json(
         f"{base}/v5/market/tickers?category=spot",
         timeout=6
        )
        if not j:
            continue
        lst = j.get('result', {}).get('list', [])
        if not lst:
            continue
        bybit_ok = True
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('USDT'):
                upd(
                 s.replace('USDT', ''),
                 float(x.get('price24hPcnt', 0)) * 100,
                 "BYBIT", x.get('lastPrice')
                )
        break
    if not bybit_ok:
        print("ERR BYBIT BOTH DOWN!")
    try:
        j = safe_json(
         "https://api.gateio.ws/api/v4/spot/tickers",
         timeout=6
        )
        lst = j if isinstance(j, list) else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            cp = x.get('currency_pair', '')
            if cp.endswith('_USDT'):
                upd(
                 cp.replace('_USDT', ''),
                 float(x.get('change_percentage', 0)),
                 "GATE", x.get('last')
                )
    except Exception as e:
        print(f"ERR GATE: {e}")
    try:
        j = safe_json(
         "https://api.kucoin.com/api/v1/market/allTickers",
         timeout=6
        )
        lst = j.get('data', {}).get('ticker', []) if j else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('-USDT'):
                upd(
                 s.replace('-USDT', ''),
                 float(x.get('changeRate', 0)) * 100,
                 "KUCOIN", x.get('last')
                )
    except Exception as e:
        print(f"ERR KUCOIN: {e}")
    try:
        j = safe_json(
         "https://api.bitget.com/api/v2/spot/market/tickers",
         timeout=6
        )
        lst = j.get('data', []) if j else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('USDT'):
                upd(
                 s.replace('USDT', ''),
                 float(x.get('change24h', 0)),
                 "BITGET", x.get('lastPr')
                )
    except Exception as e:
        print(f"ERR BITGET: {e}")
    try:
        j = safe_json(
         "https://api.mexc.com/api/v3/ticker/24hr",
         timeout=6
        )
        lst = j if isinstance(j, list) else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('USDT'):
                upd(
                 s.replace('USDT', ''),
                 float(x.get('priceChangePercent', 0)),
                 "MEXC", x.get('lastPrice')
                )
    except Exception as e:
        print(f"ERR MEXC: {e}")
    try:
        j = safe_json(
         "https://data-api.binance.vision/api/v3/ticker/24hr",
         timeout=6
        )
        lst = j if isinstance(j, list) else []
        if not lst:
            j = safe_json(
             "https://api.binance.com/api/v3/ticker/24hr",
             timeout=6
            )
            lst = j if isinstance(j, list) else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('USDT'):
                upd(
                 s.replace('USDT', ''),
                 float(x.get('priceChangePercent', 0)),
                 "BINANCE", x.get('lastPrice')
                )
    except Exception as e:
        print(f"ERR BINANCE: {e}")
    try:
        j = safe_json(
         "https://www.okx.com/api/v5/market/tickers?instType=SPOT",
         timeout=6
        )
        lst = j.get('data', []) if j else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            inst = x.get('instId', '')
            if inst.endswith('-USDT'):
                s = inst.replace('-USDT', '')
                try:
                    last = float(x.get('last', 0))
                    op = float(x.get('open24h', 0) or 0)
                    if op > 0:
                        upd(s, (last-op)/op*100, "OKX", last)
                    else:
                        upd(s, float(x.get('chgUtc8', 0) or 0)*100, "OKX", last)
                except:
                    pass
    except Exception as e:
        print(f"ERR OKX: {e}")
    try:
        j = safe_json(
         "https://api.coinbase.com/v2/assets/prices?base=USD",
         timeout=6
        )
        lst = j.get('data', []) if j else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('base', '')
            ch = x.get('price_percent_change_24h')
            if ch is not None:
                upd(s, float(ch), "COINBASE", x.get('price'))
    except Exception as e:
        print(f"ERR COINBASE: {e}")
    return g, src, gp_usd, has_global
def get_oi_mcap():
    oi = {}
    mcap = {}
    mcap_chg = {}
    oi_ok = False
    for base in [
     "https://api.bybit.com",
     "https://api.bytick.com",
    ]:
        j = safe_json(
         f"{base}/v5/market/tickers?category=linear",
         timeout=8
        )
        if not j:
            continue
        lst = j.get('result', {}).get('list', [])
        if not lst:
            continue
        oi_ok = True
        for x in lst:
            if not isinstance(x, dict):
                continue
            s = x.get('symbol', '')
            if s.endswith('USDT'):
                try:
                    v = float(x.get('openInterest', 0) or 0)
                    if v > 0:
                        oi[s.replace('USDT', '').lower()+'_idr'] = v
                except:
                    pass
        break
    if not oi_ok:
        print("ERR OI BYBIT DOWN!")
    try:
        j = safe_json(
         "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page=1&sparkline=false",
         timeout=10
        )
        lst = j if isinstance(j, list) else []
        for x in lst:
            if not isinstance(x, dict):
                continue
            try:
                k = str(x.get('symbol', '')).lower()+'_idr'
                mcap[k] = float(x.get('market_cap', 0) or 0)
                mcap_chg[k] = float(x.get('market_cap_change_percentage_24h', 0) or 0)
            except:
                pass
    except Exception as e:
        print(f"ERR MCAP: {e}")
    return oi, mcap, mcap_chg
def scan():
    now = datetime.now(WIB).strftime("%H:%M WIB")
    now_ts = int(time.time())
    vol_hist = load_json(VOL_FILE)
    price_hist = load_json(PRICE_FILE)
    oi_hist = load_json(OI_FILE)
    new_vol = {}
    new_price = {}
    new_oi = {}
    tickers = get_tickers()
    gdata, gsrc, gprice, has_global = get_global()
    oi_data, mcap_data, mcap_chg_data = get_oi_mcap()
    tier_gas = []
    tier_pump = []
    tier_global = []
    tier_indo = []
    tier_bahaya = []
    tier_gap0 = []
    tier_gap1b = []
    tier_gap2 = []
    tier_breakout = []
    tier_oi = []
    tier_lead = []
    tier_watch = []
    tier_pump_lanjutan = []
    tier_volglobal = []
    tier_prepump = []
    tier_vertikal = []
    top_priority = []
    top_fill_pool = []
    USD_IDR = 16500
    try:
        j = safe_json(
         "https://indodax.com/api/tickers",
         timeout=10
        )
        tk = j.get('tickers', {}) if j else {}
        if 'usdt_idr' in tk:
            v = float(tk['usdt_idr'].get('last', 0))
            if 14000 <= v <= 19000:
                USD_IDR = v
    except Exception as e:
        print(f"ERR USD: {e}")
    for t in tickers:
        sym = t['sym']
        price = t['last']
        low = t['low']
        high = t['high']
        naik = t['naik']
        pos = t['pos']
        vol = t['vol']
        gp = gdata.get(t['pair'], 0)
        gname = gsrc.get(t['pair'], "-")
        gp_txt = f"Global {gp:.1f}% [{gname}]"
        has_g = t['pair'] in has_global
        if has_g and t['pair'] in gprice and float(gprice.get(t['pair'], 0)) > 0:
            fair = float(gprice[t['pair']]) * USD_IDR
            premium_raw = (price-fair)/fair*100 if fair > 0 else 999
            if premium_raw > 150 or premium_raw < -80:
                premium = 999
                prem_txt = "Prem ? [MAPPING?]"
            else:
                premium = premium_raw
                prem_txt = f"Prem {premium:.1f}%"
        else:
            premium = 999
            prem_txt = "Prem ? [MAPPING?]"
            if not has_g:
                gp_txt = "Global - [NO GLOBAL]"
        prem_valid = premium != 999
        prem_display = f"{premium:.0f}%" if prem_valid else "?"
        prem_ok = prem_valid and premium < 10
        prem_not_mahal = (not prem_valid) or premium < 50
        is_micro = price < 10 and vol < 500_000_000
        phist = price_hist.get(t['pair'], [])
        if isinstance(phist, dict):
            phist = [phist]
        if not isinstance(phist, list):
            phist = []
        phist = [e for e in phist if isinstance(e, dict) and now_ts-e.get("ts", 0) < 7*3600]
        vhist = vol_hist.get(t['pair'], [])
        if isinstance(vhist, dict):
            vhist = [vhist]
        if not isinstance(vhist, list):
            vhist = []
        vhist = [e for e in vhist if isinstance(e, dict) and now_ts-e.get("ts", 0) < 7*3600]
        ohist = oi_hist.get(t['pair'], [])
        if isinstance(ohist, dict):
            ohist = [ohist]
        if not isinstance(ohist, list):
            ohist = []
        ohist = [e for e in ohist if isinstance(e, dict) and now_ts-e.get("ts", 0) < 7*3600]
        p15 = get_closest(phist, now_ts, 15*60)
        p60 = get_closest(phist, now_ts, 60*60)
        v60 = get_closest(vhist, now_ts, 60*60)
        o60 = get_closest(ohist, now_ts, 60*60)
        if p15 and p15.get("price", 0) > 0:
            chg_15m = (price-p15.get("price", price))/p15.get("price", price)*100
        else:
            chg_15m = 0
        if p60 and p60.get("price", 0) > 0:
            chg_60m = (price-p60.get("price", price))/p60.get("price", price)*100
        else:
            chg_60m = 0
        if v60:
            vol_1j = vol - v60.get("vol", 0)
        else:
            vol_1j = 0
        vol_1j_ratio = vol_1j / vol * 100 if vol > 0 else 0
        vol_6h = get_vol_6h(vhist, now_ts)
        vol_ratio = vol/vol_6h if vol_6h and vol_6h > 0 else 0
        cur_oi = oi_data.get(t['pair'], 0)
        oi_1j_chg = 0
        has_oi = cur_oi > 0 and o60 is not None and o60.get("oi", 0) > 0
        if has_oi:
            oi_1j_chg = (cur_oi-o60.get("oi", 0))/o60.get("oi", 1)*100
        mcap_chg_raw = mcap_chg_data.get(t['pair'], None)
        if mcap_chg_raw is None:
            mcap_chg = 0
            has_mcap = False
        else:
            mcap_chg = mcap_chg_raw
            has_mcap = True
        vhist.append({"ts": now_ts, "vol": vol})
        new_vol[t['pair']] = vhist
        phist.append({"ts": now_ts, "price": price})
        new_price[t['pair']] = phist
        if cur_oi > 0:
            ohist.append({"ts": now_ts, "oi": cur_oi})
            new_oi[t['pair']] = ohist
        else:
            if ohist:
                new_oi[t['pair']] = ohist
        # V49.19 - Semua ENTRY/CUT/TP pake fmt_p! Biar TAG gak 10-10 lagi!
        ent_low = min(low*1.01, price*0.99)
        ent_high = min(low*1.03, price*0.995)
        if ent_high <= ent_low:
            ent_low = price*0.98
            ent_high = price*0.99
        ent_txt = f"{fmt_p(ent_low)}-{fmt_p(ent_high)} OB"
        cut = ent_low*0.97
        tp1 = ent_high*1.10
        tp2 = ent_high*1.25
        gap = (gp-naik) if has_g else 0
        gap_lead = gap
        if price <= ent_high*1.02:
            ob_type = "OB REAL"
        else:
            ob_type = "RETEST"
        if not is_micro and vol_1j_ratio >= 10.0 and pos < 20.0 and naik < 5.0 and vol >= 80_000_000 and chg_15m >= 0.0:
            tier_prepump.append(f"⚡ PRE-PUMP! | {sym} Rp{fmt_p(price)} | Vol 1J {vol_1j_ratio:.1f}% Pos {pos:.0f}% Naik {naik:.1f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | VOL NAIK! HARGA MASIH BAWAH! SIAP-SIAP! JANGAN BELI DULU! TUNGGU +15m >0,5%! | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!")
        if not is_micro and 30.0 <= naik <= 150.0 and pos > 70.0 and chg_15m > 3.0 and vol >= 200_000_000:
            retest = price*0.87
            retest2 = price*0.80
            tier_vertikal.append(f"👀 PUMP VERTIKAL! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH PUCUK! JANGAN BELI SEKARANG! TUNGGU RETEST {fmt_p(retest)}-{fmt_p(retest2)}! | MODAL 200rb!")
        is_tier0_bagus = has_g and gap >= 3.5 and vol >= 50_000_000 and naik < 8.0 and pos < 60
        is_tier0_watch = has_g and 2.0 <= gap < 3.5 and vol >= 50_000_000 and naik < 5.0 and pos < 60
        if is_tier0_bagus:
            tier_gap0.append((gap, f"💥 TIER 0 BAGUS! | {sym} Rp{fmt_p(price)} | GAP {gap:.1f}% BAGUS! | ENTRY {fmt_p(ent_low)}-{fmt_p(ent_high)} {ob_type} | Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
        elif is_tier0_watch:
            tier_gap0.append((gap, f"💥 TIER 0 WATCH! | {sym} Rp{fmt_p(price)} | GAP {gap:.1f}% KECIL! | ENTRY {ent_txt} | Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | TUNGGU GAP >3,5%! | MODAL 200rb!"))
        if has_g and gap > 2.0 and gp >= 3.0 and 2.0 <= naik <= 8.0 and vol >= 150_000_000 and prem_ok:
            tier_gap1b.append((gap, f"🚀 TIER 1B | {sym} Rp{fmt_p(price)} | GAP {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% [{gname}] | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
        if has_g and gap > 2.0 and naik >= 0.5 and chg_15m > 0.0 and vol >= 100_000_000 and vol_1j_ratio >= 2.0 and pos < 35 and prem_ok:
            tier_gap2.append((gap, f"🔥 TIER 2 | {sym} Rp{fmt_p(price)} | GAP {gap:.1f}% | Indo {naik:.1f}% +15m {chg_15m:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
        # V49.19 - GLOBAL LEAD dihitung DULU! Biar BREAKOUT bisa skip kalo udah LEAD!
        anti_crash_oi = has_oi and oi_1j_chg > 1.0 and (mcap_chg > -5.0 or not has_mcap)
        anti_crash_vol = vol_1j_ratio >= 2.0 and (mcap_chg > -5.0 or not has_mcap)
        anti_crash_kuat = gp >= 12.0 and gap_lead > 3.0
        anti_crash_ok = anti_crash_oi or anti_crash_vol or anti_crash_kuat
        if mcap_chg == 0 and (vol_1j_ratio >= 2.0 or gp >= 12.0):
            anti_crash_ok = True
        is_global_lead_kuat = has_g and gp >= 12.0 and gap_lead > 5.0 and 0.0 <= naik <= 15.0 and pos <= 50 and 200_000_000 <= vol <= 2_000_000_000 and chg_15m > -1.0 and not is_micro
        if is_global_lead_kuat:
            anti_crash_ok = True
        is_global_lead_a = (
         has_g and gp >= 5.0 and gap_lead > 1.0
         and prem_ok and 0.0 <= naik <= 15.0
         and 20_000_000 <= vol <= 2_000_000_000
         and pos <= 50 and chg_15m > -1.0 and anti_crash_ok and not is_micro
        )
        is_global_lead_b = (
         has_g and gp >= 12.0 and gap_lead > 5.0
         and 0.0 <= naik <= 15.0 and pos <= 50
         and 200_000_000 <= vol <= 2_000_000_000
         and chg_15m > -1.0 and not is_micro
        )
        is_global_lead = is_global_lead_a or is_global_lead_b
        if is_global_lead:
            lead_entry = price
            lead_cut = price*0.95
            lead_tp1 = price*1.10
            lead_tp2 = price*1.25
            score_lead = gp + gap_lead
            jalur = "B-KUAT" if is_global_lead_b and not is_global_lead_a else "A"
            tier_lead.append((score_lead, f"🌍 GLOBAL LEAD [{jalur}]! | {sym} Rp{fmt_p(price)} | Global {gp:.1f}% GAP {gap_lead:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | OI {oi_1j_chg:.1f}% MCAP {mcap_chg:.1f}% | ENTRY {fmt_p(lead_entry)} MARKET! | CUT {fmt_p(lead_cut)} | TP1 {fmt_p(lead_tp1)} TP2 {fmt_p(lead_tp2)} | MODAL 200rb!"))
            top_priority.append((score_lead+100, f"🏆 TOP [GLOBAL LEAD]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(lead_entry)} MARKET! | CUT {fmt_p(lead_cut)} | TP1 {fmt_p(lead_tp1)} TP2 {fmt_p(lead_tp2)} | Global {gp:.1f}% GAP {gap_lead:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!"))
        breakout_global_ok = (has_g and gp >= -1.0) or (vol >= 500_000_000 and chg_15m > 0.5)
        # V49.19 - Kalo udah GLOBAL LEAD + Naik <10%, jangan masuk BREAKOUT! Biar gak dobel!
        skip_breakout_for_lead = is_global_lead and naik < 10.0
        is_breakout_gede = (
         not skip_breakout_for_lead and not is_micro and 10.0 <= naik <= 30.0 and 40 <= pos <= 70 and vol >= 1_000_000_000 and chg_15m > 0.0
         and breakout_global_ok and prem_not_mahal
        )
        if is_breakout_gede:
            br_entry = price*0.97
            br_cut = price*0.93
            br_tp1 = price*1.10
            br_tp2 = price*1.25
            score_br = vol/1e9*10 + naik + 30
            tier_breakout.append((score_br, f"🚀 BREAKOUT! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt_p(br_entry)} | CUT {fmt_p(br_cut)} | TP1 {fmt_p(br_tp1)} TP2 {fmt_p(br_tp2)} | MODAL 200rb!"))
            top_priority.append((score_br+25, f"🏆 TOP [BREAKOUT]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(br_entry)} | CUT {fmt_p(br_cut)} | TP1 {fmt_p(br_tp1)} TP2 {fmt_p(br_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
            top_fill_pool.append((score_br+25, f"🏆 TOP [BREAKOUT]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(br_entry)} | CUT {fmt_p(br_cut)} | TP1 {fmt_p(br_tp1)} TP2 {fmt_p(br_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_breakout_menengah = (
         not skip_breakout_for_lead and not is_micro and 8.0 <= naik <= 30.0 and 35 <= pos <= 70 and 200_000_000 <= vol < 1_000_000_000
         and chg_15m > 0.0 and breakout_global_ok and prem_not_mahal
        )
        if is_breakout_menengah:
            bm_entry = price*0.97
            bm_cut = price*0.93
            score_bm = vol/1e9*10 + naik + 25
            tier_breakout.append((score_bm, f"🚀 BREAKOUT MENENGAH! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | VOL MENENGAH TAPI BREAKOUT! ENTRY {fmt_p(bm_entry)} | CUT {fmt_p(bm_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | MODAL 200rb!"))
            top_priority.append((score_bm+20, f"🏆 TOP [BREAKOUT MENENGAH]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(bm_entry)} | CUT {fmt_p(bm_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
            top_fill_pool.append((score_bm+20, f"🏆 TOP [BREAKOUT MENENGAH]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(bm_entry)} | CUT {fmt_p(bm_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        # V49.19 - BREAKOUT KECIL wajib +15m >0! Bukan >-1! BEAM Flat ditolak!
        is_breakout_kecil = (
         not skip_breakout_for_lead and not is_micro and 8.0 <= naik <= 25.0 and 30 <= pos <= 65 and 15_000_000 <= vol < 200_000_000
         and chg_15m > 0.0 and prem_valid and premium < 20 and has_g and gp >= -1.0
        )
        if is_breakout_kecil:
            bk_entry = price*0.97
            bk_cut = price*0.93
            score_bk = naik + 15
            tier_breakout.append((score_bk, f"🚀 BREAKOUT KECIL! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | VOL KECIL TAPI BREAKOUT! ENTRY {fmt_p(bk_entry)} | CUT {fmt_p(bk_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | MODAL 200rb!"))
            top_priority.append((score_bk+10, f"🏆 TOP [BREAKOUT KECIL]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(bk_entry)} | CUT {fmt_p(bk_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
            top_fill_pool.append((score_bk+10, f"🏆 TOP [BREAKOUT KECIL]! | {sym} Rp{fmt_p(price)} | ENTRY {fmt_p(bk_entry)} | CUT {fmt_p(bk_cut)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_breakout_any = is_breakout_gede or is_breakout_menengah or is_breakout_kecil
        is_oi_real = (
         has_oi and oi_1j_chg > 1.0
         and (mcap_chg > -5.0 or not has_mcap)
         and chg_15m > 0.0 and chg_60m > -5.0
         and (price/high > 0.75 if high > 0 else False)
         and 0 <= naik <= 20.0 and pos <= 50
         and vol >= 200_000_000 and prem_valid and premium < 15
        )
        is_volglobal = (
         (not has_oi)
         and vol_1j_ratio >= 2.0 and has_g and gp >= 2.0
         and chg_15m > 0.0 and chg_60m > -5.0
         and (price/high > 0.75 if high > 0 else False)
         and 0 <= naik <= 20.0 and pos <= 50
         and vol >= 200_000_000 and prem_valid and premium < 15
         and gap > 1.0
        )
        oi_ok_for_breakout = is_oi_real or is_volglobal
        mcap_ok_for_breakout = True if is_oi_real else (has_g and gp >= 2.0)
        if is_oi_real:
            oi_cut = price*0.95
            oi_tp1 = price*1.10
            oi_tp2 = price*1.25
            score_oi = oi_1j_chg + (gp if has_g else 0) + naik
            tier_oi.append((score_oi, f"🔥 OI REAL! | {sym} Rp{fmt_p(price)} | OI +{oi_1j_chg:.1f}% MCAP {mcap_chg:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(oi_cut)} | TP1 {fmt_p(oi_tp1)} TP2 {fmt_p(oi_tp2)} | MODAL 200rb!"))
            top_priority.append((score_oi+30, f"🏆 TOP [OI REAL]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(oi_cut)} | TP1 {fmt_p(oi_tp1)} TP2 {fmt_p(oi_tp2)} | OI +{oi_1j_chg:.1f}% MCAP {mcap_chg:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_volglobal:
            vg_cut = price*0.95
            vg_tp1 = price*1.10
            vg_tp2 = price*1.25
            score_vg = vol_1j_ratio + (gp if has_g else 0) + naik
            tier_volglobal.append((score_vg, f"🔥 VOL+GLOBAL! | {sym} Rp{fmt_p(price)} | Vol 1J {vol_1j_ratio:.1f}% Global {gp:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(vg_cut)} | TP1 {fmt_p(vg_tp1)} TP2 {fmt_p(vg_tp2)} | MODAL 200rb!"))
            top_priority.append((score_vg+28, f"🏆 TOP [VOL+GLOBAL]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(vg_cut)} | TP1 {fmt_p(vg_tp1)} TP2 {fmt_p(vg_tp2)} | Vol 1J {vol_1j_ratio:.1f}% Global {gp:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        is_global_lead_now = is_global_lead
        is_oi_breakout = (10.0 <= naik <= 30.0 and 40 <= pos <= 70 and vol >= 1_000_000_000) or (oi_ok_for_breakout and mcap_ok_for_breakout and vol >= 200_000_000) or is_global_lead_now
        is_koreksi_bareng = chg_15m < 0 and has_g and gp < 2.0
        is_bahaya_beneran = (
         ((pos > 92 and naik > 35 and chg_15m > 0) or (chg_15m < -7.0 and pos > 90 and naik > 35))
         and not is_oi_breakout and not is_koreksi_bareng and not is_micro
        )
        is_bahaya_mahal = prem_valid and has_g and 50 < premium < 150 and naik >= 20.0 and pos >= 60 and not is_oi_breakout and not is_micro
        is_indo_mahal_80 = prem_valid and has_g and premium >= 80 and naik >= 15.0 and pos >= 50 and not is_oi_breakout and not is_micro
        is_indo_lead_watch = prem_valid and has_g and 30 < premium < 150 and 0 <= naik <= 10.0 and pos < 20 and chg_15m >= -2.0 and vol >= 30_000_000 and not is_oi_breakout and not is_bahaya_beneran and not is_bahaya_mahal and not is_breakout_any and not is_global_lead
        is_indo_mahal_bawah = (
         prem_valid and has_g and 50 <= premium < 150 and 8.0 <= naik <= 20.0 and 30 <= pos <= 60
         and vol >= 15_000_000 and gp < 2.0 and chg_15m > -2.0
         and not is_oi_breakout and not is_bahaya_beneran and not is_bahaya_mahal and not is_breakout_any and not is_global_lead
        )
        # V49.19 - WATCH PREM ?! skip kalo udah BREAKOUT / GLOBAL LEAD! Biar ZIL gak dobel!
        is_watch_prem_unk = (
         (not prem_valid) and has_g and 8.0 <= naik <= 25.0 and 30 <= pos <= 65
         and vol >= 50_000_000 and chg_15m > -2.0
         and not is_oi_breakout and not is_bahaya_beneran and not is_breakout_any and not is_global_lead
        )
        is_pump_lanjutan = (not is_micro and 30.0 <= naik <= 60.0 and 40 <= pos <= 70 and 20_000_000 <= vol <= 500_000_000 and prem_valid and (premium < -20 or premium > 30) and -3.0 <= chg_15m <= 1.0 and not is_oi_breakout and not is_bahaya_beneran and not is_breakout_any and not is_global_lead)
        is_trending = (not is_micro and 20.0 <= naik <= 65.0 and 100_000_000 <= vol <= 2_000_000_000 and 30 <= pos <= 85 and 0.0 < chg_15m <= 3.0 and prem_valid and -20 <= premium <= 30 and not is_oi_breakout and not is_breakout_any and not is_global_lead)
        is_indo_pump = (
         not is_micro and 20.0 <= naik <= 60.0 and 40 <= pos <= 85
         and vol >= 100_000_000 and -2.0 <= chg_15m <= 5.0
         and not is_oi_breakout and not is_bahaya_beneran and not is_bahaya_mahal and not is_breakout_any and not is_global_lead
        )
        if is_indo_lead_watch:
            tier_watch.append(f"👀 WATCH INDO LEAD! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU +15m >0,5%! | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!")
        if is_indo_mahal_bawah:
            tier_watch.append(f"👀 INDO MAHAL BAWAH! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL {prem_display} TAPI MASIH BAWAH! Pos {pos:.0f}%! JANGAN BAHAYA! TUNGGU GLOBAL NYUSUL / RETEST! | ENTRY {fmt_p(price*0.95)} | CUT {fmt_p(price*0.92)} | TP1 {fmt_p(price*1.10)} | MODAL 200rb!")
        if is_watch_prem_unk:
            tier_watch.append(f"👀 WATCH PREM ?! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | PREM GAK TAU! MAPPING? JANGAN BILANG MAHAL! TUNGGU PREM VALID! | ENTRY {fmt_p(price*0.95)} | CUT {fmt_p(price*0.92)} | TP1 {fmt_p(price*1.10)} | MODAL 200rb!")
        if is_pump_lanjutan:
            pl_cut = price*0.93
            pl_tp1 = price*1.15
            pl_tp2 = price*1.30
            tier_pump_lanjutan.append(f"👀 PUMP LANJUTAN! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU +15m >0,5%! | ENTRY {fmt_p(price)} | CUT {fmt_p(pl_cut)} | TP1 {fmt_p(pl_tp1)} TP2 {fmt_p(pl_tp2)} | MODAL 200rb!")
        if is_trending:
            tier_pump_lanjutan.append(f"🔥 WATCH TRENDING! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TRENDING! TUNGGU +15m >0,5%! | ENTRY {fmt_p(price)} | CUT {fmt_p(price*0.95)} | TP1 {fmt_p(price*1.10)} TP2 {fmt_p(price*1.25)} | MODAL 200rb!")
        if is_indo_pump:
            tier_pump_lanjutan.append(f"👀 INDO PUMP! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO PUMP TANPA GLOBAL! TUNGGU RETEST MA7! JANGAN KEJAR! | ENTRY {fmt_p(price*0.90)} | CUT {fmt_p(price*0.87)} | TP1 {fmt_p(price*1.10)} | MODAL 200rb!")
        if is_bahaya_beneran or is_bahaya_mahal or is_indo_mahal_80:
            if is_indo_mahal_80 and not is_bahaya_beneran:
                tier_bahaya.append(f"⛔ BAHAYA INDO MAHAL 80%! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL {prem_display} DARI GLOBAL! JANGAN BELI!")
            elif is_bahaya_mahal and not is_bahaya_beneran:
                tier_bahaya.append(f"⛔ BAHAYA MAHAL! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL {prem_display}! JANGAN BELI!")
            else:
                tier_bahaya.append(f"⛔ BAHAYA PUMP! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH PUCUK! JANGAN KEJAR!")
            continue
        score_gas = vol_1j_ratio + (vol_ratio*2 if vol_ratio else 0)
        gas_chg_ok = True
        if p15 is not None and p60 is not None:
            gas_chg_ok = abs(chg_15m) < 1.5 and abs(chg_60m) < 2.0
        if 0 <= naik <= 4.0 and 5 <= pos <= 35 and gas_chg_ok and vol >= 80_000_000 and vol_1j_ratio >= 1.5 and has_g and gp >= 1.0:
            tier_gas.append((score_gas, f"⛽ GAS AWAL! | {sym} Rp{fmt_p(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn (6J {vol_ratio:.1f}x, 1J {vol_1j_ratio:.1f}%) | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
            if gap > 0.0 or gp >= 1.0:
                top_priority.append((score_gas+10, f"🏆 TOP [GAS AWAL]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_pump_cepet = (
         0 <= naik <= 6.0 and 5 <= pos <= 50 and vol >= 50_000_000
         and vol_ratio >= 1.3 and vol_1j_ratio >= 2.0 and has_g and gp >= 0.5
        )
        if is_pump_cepet:
            score_pump = vol_1j_ratio + (vol_ratio*3 if vol_ratio else 0)
            tier_pump.append((score_pump, f"🚀 PUMP CEPET! | {sym} Rp{fmt_p(price)} | Vol 6J {vol_ratio:.1f}x (1J {vol_1j_ratio:.1f}%) | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
            if gap > 0.0 or gp >= 0.5:
                top_priority.append((score_pump+20, f"🏆 TOP [PUMP CEPET]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        # V49.19 - BANDAR INDO wajib Vol 1J >=0,5%! XDC + BEAT STALE ditolak!
        is_indo_a = vol_ratio >= 2.5 and vol_6h and vol_6h >= 20_000_000 and 0 <= naik <= 3.0 and 15 <= pos <= 45 and vol >= 150_000_000 and vol_1j_ratio >= 0.5
        is_indo_b = vol >= 300_000_000 and vol_ratio >= 1.5 and 0 <= naik <= 5.0 and 10 <= pos <= 50 and vol_1j_ratio >= 0.5
        if is_indo_a or is_indo_b:
            tipe = "A-MELEDAK" if is_indo_a else "B-GEDE"
            score_indo = vol_1j_ratio + (vol_ratio*3 if vol_ratio else 0)
            tier_indo.append((score_indo, f"👑 BANDAR INDO [{tipe}]! | {sym} Rp{fmt_p(price)} | Vol 6J {vol_ratio:.1f}x (1J {vol_1j_ratio:.1f}%) | Naik {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
            top_priority.append((score_indo+18, f"🏆 TOP [BANDAR INDO]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
            top_fill_pool.append((score_indo+18, f"🏆 TOP [BANDAR INDO]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_global_a = has_g and gp >= 3.0 and 0.3 <= naik <= 5.0 and pos <= 45 and vol >= 150_000_000 and prem_ok
        is_global_b = has_g and gp >= 5.0 and 0 <= naik <= 5.0 and pos <= 45 and vol >= 80_000_000 and prem_ok
        is_global_c = has_g and gp >= 2.0 and 0 <= naik <= 3.0 and pos <= 30 and vol >= 200_000_000 and prem_ok
        if is_global_a or is_global_b or is_global_c:
            if is_global_a:
                tipe = "A-GLOBAL"
            elif is_global_b:
                tipe = "B-GLOBAL"
            else:
                tipe = "C-GLOBAL"
            score_global = gp + vol_1j_ratio
            tier_global.append((score_global, f"🌍 BULLISH GLOBAL [{tipe}]! | {sym} Rp{fmt_p(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | MODAL 200rb!"))
            top_priority.append((score_global+15, f"🏆 TOP [BULLISH GLOBAL]! | {sym} Rp{fmt_p(price)} | ENTRY {ent_txt} | CUT {fmt_p(cut)} | TP1 {fmt_p(tp1)} TP2 {fmt_p(tp2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
    save_json(VOL_FILE, new_vol)
    save_json(PRICE_FILE, new_price)
    save_json(OI_FILE, new_oi)
    def srt(lst):
        return [x[1] for x in sorted(lst, key=lambda y: y[0], reverse=True)]
    tier_gas_s = srt(tier_gas)
    tier_pump_s = srt(tier_pump)
    tier_indo_s = srt(tier_indo)
    tier_global_s = srt(tier_global)
    tier_gap0_s = srt(tier_gap0)
    tier_gap1b_s = srt(tier_gap1b)
    tier_gap2_s = srt(tier_gap2)
    tier_breakout_s = srt(tier_breakout)
    tier_oi_s = srt(tier_oi)
    tier_volglobal_s = srt(tier_volglobal)
    tier_lead_s = srt(tier_lead)
    top_s = srt(top_priority)
    top_global = [x for x in top_s if "[GLOBAL LEAD]" in x]
    top_other = [x for x in top_s if "[GLOBAL LEAD]" not in x]
    seen = set()
    top_5 = []
    for line in top_global:
        try:
            sp = line.split("|")[1].strip().split(" ")[0]
        except:
            sp = line
        if sp not in seen:
            seen.add(sp)
            top_5.append(line)
        if len(top_5) >= 2:
            break
    for line in top_other:
        try:
            sp = line.split("|")[1].strip().split(" ")[0]
        except:
            sp = line
        if sp not in seen:
            seen.add(sp)
            top_5.append(line)
        if len(top_5) >= 5:
            break
    if len(top_5) < 5:
        fill_sorted = sorted(top_fill_pool, key=lambda y: y[0], reverse=True)
        for _, cand in fill_sorted:
            if len(top_5) >= 5:
                break
            try:
                sp = cand.split("|")[1].strip().split(" ")[0]
            except:
                sp = cand
            if sp not in seen:
                seen.add(sp)
                top_5.append(cand)
    msg = f"=== V49.19 - FINAL FREEZE! NO MORE VERSION! {now} - {len(tickers)} KOINS ===\n"
    msg += "🏆 TOP 5 ENTRI [2 GLOBAL LEAD + 3 LAINNYA]:\n"
    msg += ("\n".join(top_5) if top_5 else "Belum ada TOP 5!") + "\n\n"
    msg += "🌍 GLOBAL LEAD PRIORITY [MAX 5 - LISTA + SAHARA + MYRO!]:\n"
    msg += ("\n".join(tier_lead_s[:5]) if tier_lead_s else "Gak ada GLOBAL LEAD!") + "\n\n"
    msg += "⚡ PRE-PUMP [MAX 5]:\n"
    msg += ("\n".join(tier_prepump[:5]) if tier_prepump else "Gak ada PRE-PUMP!") + "\n\n"
    msg += "👀 PUMP VERTIKAL [MAX 5]:\n"
    msg += ("\n".join(tier_vertikal[:5]) if tier_vertikal else "Gak ada PUMP VERTIKAL!") + "\n\n"
    msg += "👀 WATCH INDO LEAD + INDO MAHAL BAWAH + PREM ?! [MAX 5]:\n"
    msg += ("\n".join(tier_watch[:5]) if tier_watch else "Gak ada WATCH!") + "\n\n"
    msg += "👀 WATCH PUMP LANJUTAN + TRENDING + INDO PUMP [MAX 5]:\n"
    msg += ("\n".join(tier_pump_lanjutan[:5]) if tier_pump_lanjutan else "Gak ada PUMP LANJUTAN!") + "\n\n"
    msg += "⛽ TIPE 1 - GAS AWAL [MAX 5]:\n"
    msg += ("\n".join(tier_gas_s[:5]) if tier_gas_s else "Belum ada GAS AWAL!") + "\n\n"
    msg += "🚀 TIPE 1 - PUMP CEPET [MAX 5]:\n"
    msg += ("\n".join(tier_pump_s[:5]) if tier_pump_s else "Belum ada PUMP CEPET!") + "\n\n"
    msg += "🌍 TIPE 1 - BULLISH GLOBAL [MAX 5]:\n"
    msg += ("\n".join(tier_global_s[:5]) if tier_global_s else "Belum ada BULLISH GLOBAL!") + "\n\n"
    msg += "👑 TIPE 1 - BANDAR INDO [MAX 5]:\n"
    msg += ("\n".join(tier_indo_s[:5]) if tier_indo_s else "Belum ada BANDAR INDO!") + "\n\n"
    msg += "💥 TIPE 1 - TIER 0 GAP [MAX 5 - GAP 3,5%+ = BAGUS!]:\n"
    msg += ("\n".join(tier_gap0_s[:5]) if tier_gap0_s else "Belum ada GAP!") + "\n\n"
    msg += "🚀 TIPE 1 - TIER 1B GAP [MAX 5]:\n"
    msg += ("\n".join(tier_gap1b_s[:5]) if tier_gap1b_s else "Tidak ada") + "\n\n"
    msg += "🔥 TIPE 1 - TIER 2 GAP [MAX 5]:\n"
    msg += ("\n".join(tier_gap2_s[:5]) if tier_gap2_s else "Tidak ada") + "\n\n"
    msg += "🚀 TIPE 2 - BREAKOUT KECIL + MENENGAH + GEDE [MAX 5 - GAK ADA DEAD ZONE!]:\n"
    msg += ("\n".join(tier_breakout_s[:5]) if tier_breakout_s else "Belum ada BREAKOUT!") + "\n\n"
    msg += "🔥 TIPE 3A - OI REAL [MAX 5]:\n"
    msg += ("\n".join(tier_oi_s[:5]) if tier_oi_s else "Belum ada OI REAL!") + "\n\n"
    msg += "🔥 TIPE 3B - VOL+GLOBAL [MAX 5]:\n"
    msg += ("\n".join(tier_volglobal_s[:5]) if tier_volglobal_s else "Belum ada VOL+GLOBAL!") + "\n\n"
    msg += "🌍 TIPE 4 - GLOBAL LEAD [MAX 5]:\n"
    msg += ("\n".join(tier_lead_s[:5]) if tier_lead_s else "Belum ada GLOBAL LEAD!") + "\n\n"
    msg += "⛔ PUMP BAHAYA [MAX 10 - KOREKSI BARENG BUKAN BAHAYA + MICRO FILTER + 999 FIX!]:\n"
    msg += ("\n".join(tier_bahaya[:10]) if tier_bahaya else "Gak ada pump bahaya!") + "\n\n"
    msg += "📌 V49.19 FINAL FREEZE! POLA KOIN MAU LARI! GLOBAL LEAD 2 JALUR! BREAKOUT 3 UKURAN! TIER 0 GAP 3,5%+! CJL BLACKLIST! PRE-PUMP = SIAP-SIAP! TOP = BELI! VERTIKAL = TUNGGU RETEST! CEK HARGA LIVE! JANGAN BELI KALO UDAH +5% DARI ENTRY! CUT 3-7%! TP1 10% TP2 25%! MANUAL! Bot tiap 5 menit!\n"
    return msg
if __name__ == "__main__":
    send_tele(scan())
