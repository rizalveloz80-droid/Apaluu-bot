# === V49.6 FIX v3.3 - FULL! V2 + V3 + V3.1 + V3.2 + GLOBAL LEAD FIX + VOL TIPIS + LABEL FIX! ===
# YANG TETAP - JANGAN DIHAPUS!
# 1. INDR + SKYA DI-BLACKLIST! NVDAX / TSLAX TETAP! [TOKEN SAHAM]!
# 2. STG DI WATCH MAINTENANCE! GAK DI-BLACKLIST!
# 3. TOP DINAMIS! [N GLOBAL LEAD + M LAINNYA]!
# 4. fmt() koma! Global MEDIAN! Prem MEDIAN! Mapping +-50%! Vol delta! OI tanpa MCAP!
# 5. GLOBAL LEAD PRIORITY! 4 TIPE! BREAKOUT! OI! VOL+GLOBAL!
# 6. KOREKSI BAHAYA! BREAKOUT EXT! WATCH KOREKSI! DEAD CAT SEMUA TIPE!
# 7. RADAR GRIND AWAL! RIVER PAS 14.000! TREND GRIND! RIVER PAS 20.000! DIVERGENSI! MYRO!
# YANG BARU DI V3.3 - GLOBAL LEAD FIX!
# 8. GLOBAL LEAD: +15m >= -2% + +1J >= -2%! Kalo -3%, jangan masuk! Tunggu mantul!
# 9. VOL TIPIS WARNING! Vol <50Mn = "WAJIB LIMIT! JANGAN MARKET! SLIPPAGE GEDE!"! INJ 20Mn!
# 10. LABEL DIVERGENSI FIX! Naik 0% = "INDO FLAT!"! Naik >0% = "INDO NAIK!"! NEON FIX!
# 11. GAP KASAR LABEL! GAP = Global 24J - Indo Low-to-Last! Kasar! Bukan 24J vs 24J!
import requests, os, json, time, statistics
from datetime import datetime
import pytz
TELE_TOKEN = os.getenv('TELE_TOKEN')
TELE_CHAT_ID = os.getenv('TELE_CHAT_ID') or os.getenv('CHAT_ID')
WIB = pytz.timezone('Asia/Jakarta')
HOLD_LIST={'btc_idr','qnt_idr','aih_idr','mct_idr','onl_idr','home_idr'}
BLACKLIST={
    'usdt_idr','usdc_idr','dai_idr','busd_idr','usde_idr','paxg_idr','xaut_idr','xaus_idr','eurc_idr','usdp_idr','tusd_idr','gusd_idr','usdd_idr','wbtc_idr','weth_idr','weur_idr',
    'btc_idr','eth_idr','bnb_idr','sol_idr','xrp_idr','ada_idr','doge_idr','trx_idr','dot_idr','matic_idr','avax_idr','link_idr','ltc_idr','bch_idr','etc_idr','xlm_idr','uni_idr',
    'luna_idr','lunc_idr','ftt_idr','ustc_idr','luna2_idr','btt_idr','bttc_idr','dgb_idr','qtum_idr','waves_idr','zrx_idr','omg_idr','bat_idr','ont_idr','iost_idr','sc_idr','zcash_idr','dash_idr','xem_idr','bcd_idr','bcha_idr',
    'shib_idr','pepe_idr','floki_idr','bonk_idr','wif_idr','ern_idr',
    'ondo_idr','hot_idr','sui_idr','cjl_idr','bome_idr','nom_idr','mpro_idr','amp_idr','unmd_idr','kdag_idr',
    'bsv_idr','vet_idr','fil_idr','eos_idr','xtz_idr','neo_idr','aave_idr','comp_idr','mkr_idr','snx_idr','yfi_idr','mana_idr','axs_idr','slp_idr','chz_idr',
    'flow_idr','icp_idr','near_idr','egld_idr','hbar_idr','algo_idr','ftm_idr','one_idr','klay_idr','celo_idr','rvn_idr',
    'ena_idr','hype_idr','pengu_idr','fanc_idr','mog_idr','edena_idr','msftx_idr',
    'indr_idr',
    'skya_idr',
}
MAINTENANCE_LIST={'stg_idr'}
MAINTENANCE_NOTE={'stg_idr':'MERGER ke ZRO! Deposit dihentikan! Bisa terbang! Jangan hold sampe delist!'}
TOKEN_SAHAM={'NVDAX','TSLAX','AAPLX','MSFTX','AMZNX','GOOGLX','METAX'}
VOL_FILE="vol_history.json"; PRICE_FILE="price_history.json"; OI_FILE="oi_history.json"
def fmt(p):
    try: p=float(p)
    except: return "0"
    if p < 1000: return f"{p:.2f}".replace(".", ",")
    return f"{p:.0f}"
def disp(sym):
    if sym in TOKEN_SAHAM: return sym+" [TOKEN SAHAM]"
    return sym
def load_json(f):
    if os.path.exists(f):
        try:
            d=json.load(open(f)); return d if isinstance(d,dict) else {}
        except Exception as e: print(f"ERR LOAD {f}: {e}"); return {}
    return {}
def save_json(f,d):
    try: json.dump(d, open(f,"w"))
    except Exception as e: print(f"ERR SAVE {f}: {e}")
def get_closest(hist_list, now_ts, target_age):
    best=None; best_diff=999999
    if not isinstance(hist_list, list): return None
    for e in hist_list:
        if not isinstance(e, dict): continue
        age=now_ts-e.get("ts",0)
        diff=abs(age-target_age)
        if diff<best_diff: best_diff=diff; best=e
    if best is None or best_diff>target_age*0.5: return None
    return best
def send_tele(msg):
    print(msg); msg=msg[:3800]
    try: requests.post(f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage", json={"chat_id": TELE_CHAT_ID, "text": msg}, timeout=20)
    except Exception as e: print(f"ERR TELE: {e}")
def get_tickers():
    try:
        j=requests.get("https://indodax.com/api/tickers", timeout=15).json()
        r=j.get('tickers',{}) if isinstance(j,dict) else {}
    except Exception as e: print(f"ERR INDODAX TICKERS: {e}"); return []
    out=[]
    for pair,d in r.items():
        if not pair.endswith('_idr'): continue
        if pair in BLACKLIST: continue
        if pair in HOLD_LIST: continue
        try:
            if float(d.get('vol_idr',0))<15_000_000: continue
            last=float(d.get('last',0)); low=float(d.get('low',0)); high=float(d.get('high',0)); vol=float(d.get('vol_idr',0))
        except Exception as e: print(f"ERR PARSE {pair}: {e}"); continue
        if last==0 or low==0 or high==low: continue
        pos=((last-low)/(high-low)*100) if high!=low else 0
        naik=((last-low)/low*100) if low!=0 else 0
        out.append({'pair':pair,'sym':pair.replace('_idr','').upper(),'last':last,'low':low,'high':high,'vol':vol,'pos':pos,'naik':naik})
    return out
def get_global():
    vals={}; prices={}; has_global=set()
    def upd(sym, val, name, usd_price=None):
        try: val=float(val)
        except: return
        if val>100 or val<-50: return
        key=str(sym).lower()+'_idr'
        has_global.add(key)
        vals.setdefault(key, []).append(val)
        if usd_price is not None:
            try: prices.setdefault(key, []).append(float(usd_price))
            except: pass
    h={"User-Agent":"Mozilla/5.0"}
    try:
        j=requests.get("https://api.bybit.com/v5/market/tickers?category=spot",timeout=6).json()
        for x in (j.get('result',{}).get('list',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'].replace('USDT',''), float(x.get('price24hPcnt',0))*100, "BYBIT", x.get('lastPrice'))
                except: pass
    except Exception as e: print(f"ERR BYBIT: {e}")
    try:
        j=requests.get("https://api.gateio.ws/api/v4/spot/tickers",timeout=6).json()
        for x in (j if isinstance(j,list) else []):
            if isinstance(x,dict) and x.get('currency_pair','').endswith('_USDT'):
                try: upd(x['currency_pair'].replace('_USDT',''), float(x.get('change_percentage',0)), "GATE", x.get('last'))
                except: pass
    except Exception as e: print(f"ERR GATE: {e}")
    try:
        j=requests.get("https://api.kucoin.com/api/v1/market/allTickers",timeout=6).json()
        for x in (j.get('data',{}).get('ticker',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('-USDT'):
                try: upd(x['symbol'].replace('-USDT',''), float(x.get('changeRate',0))*100, "KUCOIN", x.get('last'))
                except: pass
    except Exception as e: print(f"ERR KUCOIN: {e}")
    try:
        j=requests.get("https://api.bitget.com/api/v2/spot/market/tickers",timeout=6).json()
        for x in (j.get('data',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'].replace('USDT',''), float(x.get('change24h',0)), "BITGET", x.get('lastPr'))
                except: pass
    except Exception as e: print(f"ERR BITGET: {e}")
    try:
        j=requests.get("https://api.mexc.com/api/v3/ticker/24hr",timeout=6,headers=h).json()
        for x in (j if isinstance(j,list) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'].replace('USDT',''), float(x.get('priceChangePercent',0)), "MEXC", x.get('lastPrice'))
                except: pass
    except Exception as e: print(f"ERR MEXC: {e}")
    try:
        j=requests.get("https://data-api.binance.vision/api/v3/ticker/24hr",timeout=6,headers=h).json()
        lst=j if isinstance(j,list) else []
        if not lst: raise ValueError("EMPTY")
        for x in lst:
            if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'].replace('USDT',''), float(x.get('priceChangePercent',0)), "BINANCE", x.get('lastPrice'))
                except: pass
    except Exception as e:
        print(f"ERR BINANCE VISION: {e}")
        try:
            j=requests.get("https://api.binance.com/api/v3/ticker/24hr",timeout=6,headers=h).json()
            for x in (j if isinstance(j,list) else []):
                if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                    try: upd(x['symbol'].replace('USDT',''), float(x.get('priceChangePercent',0)), "BINANCE", x.get('lastPrice'))
                    except: pass
        except Exception as e2: print(f"ERR BINANCE2: {e2}")
    try:
        j=requests.get("https://www.okx.com/api/v5/market/tickers?instType=SPOT",timeout=6,headers=h).json()
        for x in (j.get('data',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('instId','').endswith('-USDT'):
                sym=x['instId'].replace('-USDT','')
                try:
                    last=float(x.get('last',0)); open24=float(x.get('open24h',0) or 0)
                    if open24>0: upd(sym, (last-open24)/open24*100, "OKX", last)
                except: pass
    except Exception as e: print(f"ERR OKX: {e}")
    try:
        j=requests.get("https://api.coinbase.com/v2/assets/prices?base=USD",timeout=6,headers=h).json()
        for x in (j.get('data',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('price_percent_change_24h') is not None:
                try: upd(x.get('base',''), float(x.get('price_percent_change_24h')), "COINBASE", x.get('price'))
                except: pass
    except Exception as e: print(f"ERR COINBASE: {e}")
    g={}; gprice={}; gsrc={}
    for k,v in vals.items():
        if v: g[k]=statistics.median(v); gsrc[k]="MEDIAN"
        if prices.get(k): gprice[k]=statistics.median(prices[k])
    return g, gsrc, gprice, has_global
def get_oi_mcap():
    oi={}; mcap_chg={}
    try:
        j=requests.get("https://api.bybit.com/v5/market/tickers?category=linear", timeout=8).json()
        for x in (j.get('result',{}).get('list',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('USDT'):
                try:
                    v=float(x.get('openInterest',0) or 0)
                    if v>0: oi[x['symbol'].replace('USDT','').lower()+'_idr']=v
                except: pass
    except Exception as e: print(f"ERR OI BYBIT: {e}")
    try:
        j=requests.get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page=1&sparkline=false", timeout=10).json()
        for x in (j if isinstance(j,list) else []):
            if isinstance(x,dict):
                try: mcap_chg[str(x.get('symbol','')).lower()+'_idr']=float(x.get('market_cap_change_percentage_24h',0) or 0)
                except: pass
    except Exception as e: print(f"ERR MCAP: {e}")
    return oi, mcap_chg
def scan():
    now=datetime.now(WIB).strftime("%H:%M WIB"); now_ts=int(time.time())
    vol_hist=load_json(VOL_FILE); price_hist=load_json(PRICE_FILE); oi_hist=load_json(OI_FILE)
    new_vol={}; new_price={}; new_oi={}
    tickers=get_tickers(); gdata, gsrc, gprice, has_global=get_global()
    oi_data, mcap_chg_data = get_oi_mcap()
    tier_gas=[]; tier_pumpcepet=[]; tier_global=[]; tier_indo=[]; tier_bahaya=[]; tier_bahaya_koreksi=[]
    tier_gap0=[]; tier_gap1b=[]
    tier_breakout=[]; tier_breakout_ext=[]; tier_trend_grind=[]; tier_radar=[]; tier_oi=[]; tier_lead=[]; tier_watch=[]; tier_divergensi=[]; tier_pump_lanjutan=[]; tier_volglobal=[]; tier_maintenance=[]
    top_lead=[]; top_other=[]
    USD_IDR=16500
    try:
        j=requests.get("https://indodax.com/api/tickers", timeout=10).json()
        tk=j.get('tickers',{}) if isinstance(j,dict) else {}
        if 'usdt_idr' in tk and float(tk['usdt_idr'].get('last',0))>0:
            USD_IDR=float(tk['usdt_idr']['last'])
    except Exception as e: print(f"ERR USD_IDR: {e}")
    for t in tickers:
        sym=t['sym']; price=t['last']; low=t['low']; high=t['high']; naik=t['naik']; pos=t['pos']; vol=t['vol']
        gp=gdata.get(t['pair'],0); gname=gsrc.get(t['pair'],"-"); gp_txt=f"Global {gp:.1f}% [{gname}]"
        has_g = t['pair'] in has_global
        if has_g and t['pair'] in gprice and float(gprice.get(t['pair'],0))>0:
            fair=float(gprice[t['pair']])*USD_IDR
            premium=(price-fair)/fair*100 if fair>0 else 999
            if premium>100 or premium<-50: premium=999; prem_txt="Prem ? [MAPPING?]"
            else: prem_txt=f"Prem {premium:.1f}%"
        else:
            premium=999; prem_txt="Prem - [NO GLOBAL]"
            if not has_g: gp_txt="Global - [NO GLOBAL]"
        prem_ok = premium<10
        # V3.3 - VOL TIPIS WARNING! INJ 20Mn! Jangan MARKET!
        vol_tipis = vol < 50_000_000
        vol_tipis_txt = "⚠️ VOL TIPIS! WAJIB LIMIT! JANGAN MARKET!" if vol_tipis else "VOL OK!"
        phist=[e for e in (price_hist.get(t['pair'],[]) if isinstance(price_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        vhist=[e for e in (vol_hist.get(t['pair'],[]) if isinstance(vol_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        ohist=[e for e in (oi_hist.get(t['pair'],[]) if isinstance(oi_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        p15=get_closest(phist, now_ts, 15*60); p60=get_closest(phist, now_ts, 60*60); v60=get_closest(vhist, now_ts, 60*60); o60=get_closest(ohist, now_ts, 60*60)
        chg_15m = ((price - p15.get("price",price))/p15.get("price",price)*100) if p15 and p15.get("price",0)>0 else 0
        chg_60m = ((price - p60.get("price",price))/p60.get("price",price)*100) if p60 and p60.get("price",0)>0 else 0
        vol_delta_1j = (vol - v60.get("vol",0)) if v60 else 0
        vol_share_1j = (vol_delta_1j / vol * 100) if vol>0 and v60 is not None else 0
        cur_oi = oi_data.get(t['pair'],0)
        oi_1j_chg = 0; has_oi = cur_oi>0 and o60 is not None and o60.get("oi",0)>0
        if has_oi: oi_1j_chg = (cur_oi - o60.get("oi",0)) / o60.get("oi",1) * 100
        mcap_chg = mcap_chg_data.get(t['pair'],0)
        vhist.append({"ts": now_ts, "vol": vol}); new_vol[t['pair']]=vhist
        phist.append({"ts": now_ts, "price": price}); new_price[t['pair']]=phist
        if cur_oi>0: ohist.append({"ts": now_ts, "oi": cur_oi}); new_oi[t['pair']]=ohist
        else:
            if ohist: new_oi[t['pair']]=ohist
        ent_low=min(low*1.01, price*0.99); ent_high=min(low*1.03, price*0.995)
        if ent_high<=ent_low: ent_low=price*0.98; ent_high=price*0.99
        ent_txt=f"{fmt(ent_low)}-{fmt(ent_high)} OB"
        cut=ent_low*0.97; tp1=ent_high*1.10; tp2=ent_high*1.25
        gap = (gp - naik) if has_g else 0
        if t['pair'] in MAINTENANCE_LIST:
            note=MAINTENANCE_NOTE.get(t['pair'],'MAINTENANCE! Deposit dihentikan! Bisa terbang karena supply kejepit!')
            m_cut=price*0.97; m_tp1=price*1.10
            tier_maintenance.append(f"👀 WATCH MAINTENANCE! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {note} Tunggu +15m HIJAU >0,5% baru masuk! | ENTRY {fmt(price)} | CUT {fmt(m_cut)} | TP {fmt(m_tp1)} | MODAL 200rb!")
            continue
        is_dead_cat = (high>0 and (price/high < 0.85))
        is_global_jeblok = has_g and gp < -5.0
        # === V3.2 RADAR! Detek dari AWAL! Bukan nunggu terbang! ===
        is_radar = (5.0<=naik<=25.0 and 30<=pos<=80 and vol>=200_000_000 and chg_15m>0.0 and chg_60m>1.5 and vol_share_1j>=3.0 and not is_dead_cat and not is_global_jeblok)
        is_trend_grind = (10.0<=naik<=60.0 and 75<=pos<=100 and vol>=500_000_000 and chg_15m>0.0 and chg_60m>0.0 and not is_dead_cat)
        is_breakout_ext = (50.0<=naik<=200.0 and 40<=pos<=95 and vol>=500_000_000 and chg_15m>2.0 and -5<=premium<=5 and not is_dead_cat)
        is_momentum_kuat = chg_15m>2.0 and vol>=500_000_000
        calon_bahaya = (pos>80 and naik>15) or (chg_15m<-3.0 and pos>70)
        calon_bahaya_mahal = has_g and 30<premium<100 and naik>10.0 and pos>20
        is_watch_koreksi = (calon_bahaya or calon_bahaya_mahal) and not is_breakout_ext and not is_momentum_kuat and not is_trend_grind and (-3.0<=chg_15m<=2.0) and vol>=200_000_000
        if is_radar:
            radar_cut = price*0.97; radar_tp1 = price*1.10; radar_tp2 = price*1.25
            tier_radar.append((vol_share_1j+chg_60m, f"📡 RADAR GRIND AWAL! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | BARU MAU NAIK! MASIH AWAL! | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | MODAL 200rb!"))
            top_other.append((vol_share_1j+chg_60m, f"🏆 TOP [RADAR]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% | MODAL 200rb!"))
        if is_trend_grind:
            grind_entry_low = price*0.92; grind_entry_high = price*0.95
            grind_cut = price*0.90; grind_tp1 = price*1.10; grind_tp2 = price*1.25
            tier_trend_grind.append((vol/1e9+naik, f"🌊 TREND GRIND! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn GEDE! | {gp_txt} | {prem_txt} | NAIK PELAN TAPI KONSISTEN! JANGAN MARKET DI HIGH! TUNGGU RETEST! | ENTRY {fmt(grind_entry_low)}-{fmt(grind_entry_high)} OB | CUT {fmt(grind_cut)} | TP1 {fmt(grind_tp1)} TP2 {fmt(grind_tp2)} | MODAL 200rb!"))
            top_other.append((vol/1e9+naik, f"🏆 TOP [TREND GRIND]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(grind_entry_low)}-{fmt(grind_entry_high)} OB | CUT {fmt(grind_cut)} | TP1 {fmt(grind_tp1)} TP2 {fmt(grind_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_breakout_ext:
            ext_cut = price*0.85; ext_tp1 = price*1.45; ext_tp2 = price*2.0
            tier_breakout_ext.append((vol/1e9+naik, f"🚀 BREAKOUT EXTENDED! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn GEDE! | {gp_txt} | {prem_txt} | JANGAN MARKET! TUNGGU RETEST! | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(ext_cut)} | TP1 {fmt(ext_tp1)} TP2 {fmt(ext_tp2)} | MODAL 200rb!"))
            top_other.append((vol/1e9+naik, f"🏆 TOP [BREAKOUT EXT]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(ext_cut)} | TP1 {fmt(ext_tp1)} TP2 {fmt(ext_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_watch_koreksi:
            tier_bahaya_koreksi.append(f"⚠️ WATCH BAHAYA KOREKSI! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH TINGGI! TAPI BELUM JEBOL! TUNGGU 1 CANDLE! Kalo +15m ijo >2% -> BREAKOUT EXT! Kalo +15m merah <-3% -> BAHAYA! JANGAN BELI DULU! | ENTRY {fmt(price*0.90)} | CUT {fmt(price*0.85)} | TP {fmt(price*1.20)} | MODAL 200rb!")
        is_bahaya_beneran = calon_bahaya and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar
        is_bahaya_mahal = calon_bahaya_mahal and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar
        if is_bahaya_beneran or is_bahaya_mahal:
            if is_bahaya_mahal and not is_bahaya_beneran:
                tier_bahaya.append(f"⛔ PUMP BAHAYA - MAHAL! JANGAN BELI! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL {premium:.0f}% DARI GLOBAL! UDAH NAIK! JANGAN BELI!")
            else:
                tier_bahaya.append(f"⛔ PUMP BAHAYA - UDAH PUMP! JANGAN BELI! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH PUMP! UDAH DI PUCUK / UDAH LEMES! JANGAN KEJAR!")
            continue
        # === V3.3 GLOBAL LEAD FIX! +15m +1J + VOL TIPIS! ===
        # INJ: Global 5,6% GAP 5,6% Indo 0% Pos 0% +15m 0% +1J 0% Vol 20Mn -> Lolos B! Tapi VOL TIPIS WARNING!
        # Kalo +15m -3% atau +1J -3%, jangan masuk! Tunggu mantul!
        lead_momentum_ok = (chg_15m >= -2.0 and chg_60m >= -2.0)
        is_lead_a = has_g and gp>=12.0 and gap>5.0 and 0<=naik<=6.0 and pos<=50 and prem_ok and vol>=20_000_000 and not is_dead_cat and lead_momentum_ok
        is_lead_b = has_g and gp>=5.0 and gap>=1.5 and 0<=naik<=6.0 and pos<=50 and prem_ok and vol>=20_000_000 and not is_dead_cat and lead_momentum_ok
        if is_lead_a or is_lead_b:
            tier_label = "A-KUAT" if is_lead_a else "B-PRIORITY"
            lead_cut = price*0.95; lead_tp1 = price*1.10; lead_tp2 = price*1.25
            score_lead = gp + gap
            lead_entry_txt = f"{fmt(price)} LIMIT! {vol_tipis_txt}" if vol_tipis else f"{fmt(price)} MARKET!"
            tier_lead.append((score_lead, f"🌍 GLOBAL LEAD [{tier_label}]! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% [{gname}] GAP KASAR {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | {vol_tipis_txt} | ENTRY {lead_entry_txt} | CUT {fmt(lead_cut)} | TP1 {fmt(lead_tp1)} TP2 {fmt(lead_tp2)} | MODAL 200rb!"))
            top_lead.append((score_lead, f"🏆 TOP [GLOBAL LEAD]! | {disp(sym)} Rp{fmt(price)} | ENTRY {lead_entry_txt} | CUT {fmt(lead_cut)} | TP1 {fmt(lead_tp1)} TP2 {fmt(lead_tp2)} | Global {gp:.1f}% GAP KASAR {gap:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!"))
        if has_g and gap>2.0 and vol>=100_000_000 and naik<5.0 and pos<60 and not is_dead_cat:
            tier_gap0.append((gap, f"💥 TIER 0 | {disp(sym)} Rp{fmt(price)} | GAP KASAR {gap:.1f}% | ENTRY {fmt(ent_low)}-{fmt(ent_high)} OB | Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
        if has_g and gap>2.0 and gp>=3.0 and 2.0<=naik<=8.0 and vol>=150_000_000 and prem_ok and not is_dead_cat:
            tier_gap1b.append((gap, f"🚀 TIER 1B | {disp(sym)} Rp{fmt(price)} | GAP KASAR {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% [{gname}] | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
        if 10.0<=naik<=50.0 and 40<=pos<=75 and vol>=1_000_000_000 and chg_15m>0.5 and not is_dead_cat:
            br_cut = price*0.95; br_tp1 = price*1.10; br_tp2 = price*1.25
            score_br = vol/1e9 + naik
            tier_breakout.append((score_br, f"🚀 BREAKOUT RETEST! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn GEDE! | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} BREAKOUT | CUT {fmt(br_cut)} | TP1 {fmt(br_tp1)} TP2 {fmt(br_tp2)} | MODAL 200rb!"))
            top_other.append((score_br, f"🏆 TOP [BREAKOUT]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} BREAKOUT | CUT {fmt(br_cut)} | TP1 {fmt(br_tp1)} TP2 {fmt(br_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        anti_telat = chg_15m>0.5 and chg_60m>-2.0 and (price/high>0.80 if high>0 else False)
        base_ok = 0<=naik<=30.0 and pos<=70 and vol>=500_000_000 and premium<15
        is_oi_real = has_oi and oi_1j_chg>3.0 and anti_telat and base_ok and not is_dead_cat
        is_volglobal = (not has_oi) and vol_share_1j>=5.0 and has_g and gp>=2.0 and anti_telat and base_ok and not is_dead_cat
        if is_oi_real:
            oi_cut = price*0.95; oi_tp1 = price*1.10; oi_tp2 = price*1.25
            score_oi = oi_1j_chg + (gp if has_g else 0) + naik
            tier_oi.append((score_oi, f"🔥 OI REAL! | {disp(sym)} Rp{fmt(price)} | OI +{oi_1j_chg:.1f}% 1J! MCAP {mcap_chg:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% [{gname}] | {prem_txt} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(oi_cut)} | TP1 {fmt(oi_tp1)} TP2 {fmt(oi_tp2)} | MODAL 200rb!"))
            top_other.append((score_oi, f"🏆 TOP [OI REAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(oi_cut)} | TP1 {fmt(oi_tp1)} TP2 {fmt(oi_tp2)} | OI +{oi_1j_chg:.1f}% MCAP {mcap_chg:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_volglobal:
            vg_cut = price*0.95; vg_tp1 = price*1.10; vg_tp2 = price*1.25
            score_vg = vol_share_1j + (gp if has_g else 0) + naik
            tier_volglobal.append((score_vg, f"🔥 VOL + GLOBAL! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}%! Global {gp:.1f}% [{gname}] | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(vg_cut)} | TP1 {fmt(vg_tp1)} TP2 {fmt(vg_tp2)} | MODAL 200rb!"))
            top_other.append((score_vg, f"🏆 TOP [VOL+GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(vg_cut)} | TP1 {fmt(vg_tp1)} TP2 {fmt(vg_tp2)} | Vol 1J {vol_share_1j:.1f}% Global {gp:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        is_indo_lead_watch = has_g and 30<premium<100 and 0<=naik<=10.0 and pos<20 and chg_15m>=-2.0 and vol>=30_000_000
        is_pump_lanjutan = (30.0<=naik<=60.0 and 40<=pos<=70 and 20_000_000<=vol<=200_000_000 and (premium<-20 or premium>30) and -3.0<=chg_15m<=1.0)
        if is_indo_lead_watch:
            tier_watch.append(f"👀 WATCH INDO LEAD! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL! WATCH! Tunggu +15m >0,5% baru masuk! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} | MODAL 200rb!")
        # V3.3 LABEL DIVERGENSI FIX! NEON Indo 0% = FLAT! Bukan NAIK!
        if is_global_jeblok and 0<=naik<=10.0 and vol>=200_000_000:
            indo_label = "INDO FLAT!" if naik==0 else "INDO NAIK!"
            tier_divergensi.append(f"⚠️ WATCH DIVERGENSI! | {disp(sym)} Rp{fmt(price)} | {indo_label} Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {indo_label} GLOBAL JEBLOK {gp:.1f}%! JANGAN BELI! TUNGGU GLOBAL PANTUL! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} | MODAL 200rb!")
        if is_pump_lanjutan:
            pl_cut = price*0.93; pl_tp1 = price*1.15
            tier_pump_lanjutan.append(f"👀 WATCH PUMP LANJUTAN! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU +15m HIJAU >0,5% BARU MASUK! | ENTRY {fmt(price)} | CUT {fmt(pl_cut)} | TP1 {fmt(pl_tp1)} | MODAL 200rb!")
        score_gas = vol_share_1j
        if 0<=naik<=4.0 and 5<=pos<=35 and p15 is not None and p60 is not None and abs(chg_15m)<1.5 and abs(chg_60m)<2.0 and vol>=80_000_000 and vol_share_1j>=2.0 and not is_dead_cat and not is_global_jeblok:
            tier_gas.append((score_gas, f"⛽ GAS AWAL! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_gas, f"🏆 TOP [GAS AWAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | MODAL 200rb!"))
        if 0<=naik<=5.0 and 5<=pos<=45 and vol>=150_000_000 and vol_share_1j>=3.0 and not is_dead_cat and not is_global_jeblok:
            score_pump = vol_share_1j
            tier_pumpcepet.append((score_pump, f"🚀 PUMP CEPET! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_pump, f"🏆 TOP [PUMP CEPET]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | MODAL 200rb!"))
        is_indo_a = vol>=150_000_000 and 0<=naik<=3.0 and 15<=pos<=45
        is_indo_b = vol>=300_000_000 and 0<=naik<=5.0 and 10<=pos<=50
        if (is_indo_a or is_indo_b) and not is_dead_cat and not is_global_jeblok:
            tipe="A-MELEDAK" if is_indo_a else "B-GEDE"
            score_indo = vol_share_1j
            tier_indo.append((score_indo, f"👑 BANDAR INDO [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_indo, f"🏆 TOP [BANDAR INDO]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_global_a = has_g and gp>=3.0 and 0.3<=naik<=5.0 and pos<=45 and vol>=150_000_000 and prem_ok
        is_global_b = has_g and gp>=5.0 and 0<=naik<=5.0 and pos<=45 and vol>=80_000_000 and prem_ok
        is_global_c = has_g and gp>=2.0 and 0<=naik<=3.0 and pos<=30 and vol>=200_000_000 and prem_ok
        if (is_global_a or is_global_b or is_global_c) and not is_dead_cat and not is_global_jeblok:
            tipe="A-GLOBAL" if is_global_a else ("B-GLOBAL" if is_global_b else "C-GLOBAL")
            score_global = gp + vol_share_1j
            tier_global.append((score_global, f"🌍 BULLISH GLOBAL [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_global, f"🏆 TOP [BULLISH GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
    save_json(VOL_FILE, new_vol); save_json(PRICE_FILE, new_price); save_json(OI_FILE, new_oi)
    def srt(lst): return [x[1] for x in sorted(lst, key=lambda y: y[0], reverse=True)]
    tier_gas_sorted=srt(tier_gas); tier_pump_sorted=srt(tier_pumpcepet); tier_indo_sorted=srt(tier_indo); tier_global_sorted=srt(tier_global)
    tier_gap0_sorted=srt(tier_gap0); tier_gap1b_sorted=srt(tier_gap1b)
    tier_breakout_sorted=srt(tier_breakout); tier_breakout_ext_sorted=srt(tier_breakout_ext); tier_trend_sorted=srt(tier_trend_grind); tier_radar_sorted=srt(tier_radar); tier_oi_sorted=srt(tier_oi); tier_volglobal_sorted=srt(tier_volglobal); tier_lead_sorted=srt(tier_lead)
    top_lead_sorted=srt(top_lead); top_other_sorted=srt(top_other)
    n_lead_top = min(len(top_lead_sorted), 5)
    top_5=[]; seen=set()
    for line in top_lead_sorted[:n_lead_top] + top_other_sorted:
        try: sym_part=line.split("|")[1].strip().split(" ")[0]
        except: sym_part=line
        if sym_part not in seen: seen.add(sym_part); top_5.append(line)
        if len(top_5)>=5: break
    n_other = len(top_5) - min(n_lead_top, len(top_5))
    msg=f"=== V49.6 FIX v3.3 - 4 TIPE V49.2 + GLOBAL LEAD PRIORITY V49.12 + RADAR + TREND GRIND + GLOBAL LEAD FIX! {now} - {len(tickers)} KOINS ===\n"
    msg+=f"🏆 TOP 5 ENTRI [{n_lead_top} GLOBAL LEAD + {n_other} LAINNYA]:\n"+("\n".join(top_5) if top_5 else "Belum ada TOP 5!")+"\n\n"
    msg+=f"🌍 GLOBAL LEAD PRIORITY [MAX 5]:\n"+("\n".join(tier_lead_sorted[:5]) if tier_lead_sorted else "Gak ada GLOBAL LEAD!")+"\n\n"
    msg+=f"📡 RADAR GRIND AWAL [MAX 5 - RIVER PAS 14.000! BARU MAU NAIK!]:\n"+("\n".join(tier_radar_sorted[:5]) if tier_radar_sorted else "Belum ada RADAR!")+"\n\n"
    msg+=f"🌊 TREND GRIND [MAX 5 - RIVER PAS 20.000! UDAH NAIK! TUNGGU RETEST!]:\n"+("\n".join(tier_trend_sorted[:5]) if tier_trend_sorted else "Belum ada TREND GRIND!")+"\n\n"
    msg+=f"👀 WATCH MAINTENANCE / MERGER [MAX 3 - STG GAK DI-BLACKLIST!]:\n"+("\n".join(tier_maintenance[:3]) if tier_maintenance else "Gak ada MAINTENANCE!")+"\n\n"
    msg+=f"⚠️ WATCH BAHAYA KOREKSI [MAX 5]:\n"+("\n".join(tier_bahaya_koreksi[:5]) if tier_bahaya_koreksi else "Gak ada WATCH KOREKSI!")+"\n\n"
    msg+=f"⚠️ WATCH DIVERGENSI [MAX 5 - MYRO! Indo naik! Global jeblok!]:\n"+("\n".join(tier_divergensi[:5]) if tier_divergensi else "Gak ada DIVERGENSI!")+"\n\n"
    msg+=f"👀 WATCH INDO LEAD [MAX 5]:\n"+("\n".join(tier_watch[:5]) if tier_watch else "Gak ada WATCH!")+"\n\n"
    msg+=f"👀 WATCH PUMP LANJUTAN [MAX 5]:\n"+("\n".join(tier_pump_lanjutan[:5]) if tier_pump_lanjutan else "Gak ada PUMP LANJUTAN!")+"\n\n"
    msg+=f"⛽ TIPE 1 - GAS AWAL [MAX 5]:\n"+("\n".join(tier_gas_sorted[:5]) if tier_gas_sorted else "Belum ada GAS AWAL!")+"\n\n"
    msg+=f"🚀 TIPE 1 - PUMP CEPET [MAX 5]:\n"+("\n".join(tier_pump_sorted[:5]) if tier_pump_sorted else "Belum ada PUMP CEPET!")+"\n\n"
    msg+=f"🌍 TIPE 1 - BULLISH GLOBAL [MAX 5]:\n"+("\n".join(tier_global_sorted[:5]) if tier_global_sorted else "Belum ada BULLISH GLOBAL!")+"\n\n"
    msg+=f"👑 TIPE 1 - BANDAR INDO [MAX 5]:\n"+("\n".join(tier_indo_sorted[:5]) if tier_indo_sorted else "Belum ada BANDAR INDO!")+"\n\n"
    msg+=f"💥 TIER 0 GAP [MAX 5]:\n"+("\n".join(tier_gap0_sorted[:5]) if tier_gap0_sorted else "Belum ada GAP!")+"\n\n"
    msg+=f"🚀 TIER 1B GAP [MAX 5]:\n"+("\n".join(tier_gap1b_sorted[:5]) if tier_gap1b_sorted else "Tidak ada")+"\n\n"
    msg+=f"🚀 TIPE 2 - BREAKOUT [MAX 5]:\n"+("\n".join(tier_breakout_sorted[:5]) if tier_breakout_sorted else "Belum ada BREAKOUT!")+"\n\n"
    msg+=f"🚀 TIPE 2B - BREAKOUT EXTENDED [MAX 5 - MEME!]:\n"+("\n".join(tier_breakout_ext_sorted[:5]) if tier_breakout_ext_sorted else "Belum ada BREAKOUT EXT!")+"\n\n"
    msg+=f"🔥 TIPE 3A - OI REAL [MAX 5]:\n"+("\n".join(tier_oi_sorted[:5]) if tier_oi_sorted else "Belum ada OI REAL!")+"\n\n"
    msg+=f"🔥 TIPE 3B - VOL+GLOBAL [MAX 5]:\n"+("\n".join(tier_volglobal_sorted[:5]) if tier_volglobal_sorted else "Belum ada VOL+GLOBAL!")+"\n\n"
    msg+=f"⛔ PUMP BAHAYA [MAX 5 - UDAH DIKOREKSI!]:\n"+("\n".join(tier_bahaya[:5]) if tier_bahaya else "Gak ada pump bahaya!")+"\n\n"
    msg+=f"📌 V49.6 FIX v3.3! V2 + V3 + V3.1 + V3.2 + GLOBAL LEAD FIX! GLOBAL LEAD A: >=12% GAP KASAR >5%! B: >=5% GAP KASAR >=1,5%! +15m >= -2% + +1J >= -2%! VOL TIPIS <50Mn = WAJIB LIMIT! TOP DINAMIS! STG WATCH! INDR + SKYA BLACKLIST! fmt() koma! MEDIAN! Mapping +-50%! Vol delta! OI tanpa MCAP! BAHAYA dikoreksi! DEAD CAT semua tipe! RADAR: Naik 5-25% Pos 30-80% +1J >1,5% +15m >0% Vol 1J >3%! TREND: Naik 10-60% Pos 75-100% Vol >=500Mn! DIVERGENSI LABEL FIX! CUT 3%! TP 10%! MANUAL! Bot tiap 5 menit!\n"
    return msg
if __name__=="__main__":
    send_tele(scan())
