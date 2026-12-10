# === V50.0 FIX V3.7.6 FIXED - EARLY ACCUMULATION + GLOBAL 10EX DEDUPE + TELE FIX + APE CUT + ANTI-DUPLIKAT! ===
# BASE: V3.7.5 - UDAH JALAN! TELE SPLIT! PRE-RUN STAGE -1!
# FIX V3.7.6:
# - PRE-RUN AKUMULASI: Vol 1J >=30%! Bukan 10%! Bukan 50%! Biar gak banjir, tapi tetep nangkep akumulasi!
# - PRE-RUN: STAGE -1! 2 JALUR GENERIC! GAK ADA NAMA KOIN! GAK ADA LOGO! GAK ADA CONTOH KOIN!
# - Jalur A NAIK: +5m 0,3-2,5% +15m 0,5-4,0% + Naik 0-12% + Pos 15-75 + Vol>=30Mn + Vol Surge 5m + Harga/Low<1,12 + Price/High>0,90!
# - Jalur B AKUMULASI DIEM: +5m 0,0-0,3% +15m 0,0-0,5% + Naik 0-12% + Pos 5-75 + Vol>=30Mn + Vol 5m>=max(2Mn, avg*1,5) + Vol 1J>=30% + Harga/Low<1,08 + Price/High>0,80!
# - Anti-duplikat: not pucuk + not explosive + not merambat + not radar_classic + not radar_cepet + not global jeblok!
# - Anti-spam: PRE-RUN GAK masuk should_send urgent! should_send cek baris + " | ", bukan judul!
# - Vol filter tetep 15Mn! Gak jadi 5Mn!
# - APE CUT FIX: merambat_cut = min(price*0,97, ent_low*0,97)! CUT selalu di bawah ENTRY!
# - ANTI-DUPLIKAT 2: is_breakout_ext tambah not is_pump! is_bahaya tambah not is_trending!
# - GLOBAL 10EX: BYBIT + GATE + KUCOIN + BITGET + MEXC + BINANCE + OKX + COINBASE + HTX + CRYPTO.COM! Binance Vision + Binance API dihitung 1 venue!
# - Global tampil MEDIAN x/10 EX! Contoh MEDIAN 7/10 EX!
# - send_tele cek status! Kalo gagal, mark_sent gak jalan!
# TETAP 100%: BLACKLIST! MARSCOIN GAK DI BLACKLIST! GLOBAL MEDIAN! CATCH-ALL! RADAR 2 LAPIS! PEPE DIBUKA! TOP MERAMBAT NO.1! AVA NO GLOBAL! PUMP EXPLOSIVE! TELE SPLIT! fmt CHEEMS!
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
    'shib_idr','floki_idr','bonk_idr','wif_idr','ern_idr',
    'ondo_idr','hot_idr','sui_idr','cjl_idr','bome_idr','nom_idr','mpro_idr','amp_idr','unmd_idr','kdag_idr',
    'bsv_idr','vet_idr','fil_idr','eos_idr','xtz_idr','neo_idr','aave_idr','comp_idr','mkr_idr','snx_idr','yfi_idr','mana_idr','axs_idr','slp_idr','chz_idr',
    'flow_idr','icp_idr','near_idr','egld_idr','hbar_idr','ftm_idr','one_idr','klay_idr','celo_idr','rvn_idr',
    'ena_idr','hype_idr','pengu_idr','fanc_idr','mog_idr','edena_idr','msftx_idr',
    'indr_idr','skya_idr',
}
PEPE_OPEN={'PEPE'}
NO_GLOBAL_TICKERS={'ava_idr'}
INDO_ONLY={'CST','DRX','AVA'}
GLOBAL_ALIAS={'actsol_idr':'act_idr','trollsol_idr':'troll_idr','sonic_idr':'s_idr','showtoken2_idr':'show_idr','s_idr':'s_idr','pol_idr':'pol_idr','jellyjelly_idr':'jelly_idr','jelly_idr':'jellyjelly_idr'}
DISPLAY_MAP={'ACTSOL':'ACT (ACTSOL)','TROLLSOL':'TROLL (TROLLSOL)','SONIC':'S (SONIC)','SHOWTOKEN2':'SHOW (SHOWTOKEN2)','S':'S','JELLYJELLY':'JELLYJELLY (JELLY)'}
MAINTENANCE_LIST=set(); MAINTENANCE_NOTE={}
TOKEN_SAHAM={'NVDAX','TSLAX','AAPLX','MSFTX','AMZNX','GOOGLX','METAX'}
VOL_FILE="vol_history.json"; PRICE_FILE="price_history.json"; OI_FILE="oi_history.json"; GLOBAL_FILE="global_history.json"; LAST_SEND_FILE="last_send.json"
def fmt(p):
    try: p=float(p)
    except: return "0"
    if p < 0.01: return f"{p:.8f}".replace(".", ",")
    if p < 1: return f"{p:.6f}".replace(".", ",")
    if p < 1000: return f"{p:.2f}".replace(".", ",")
    return f"{p:.0f}"
def disp(sym):
    base=sym
    if sym in DISPLAY_MAP: base=DISPLAY_MAP[sym]
    if sym in TOKEN_SAHAM: base=base+" [TOKEN SAHAM]"
    if sym in INDO_ONLY: base=base+" [INDO-ONLY]"
    if sym in PEPE_OPEN: base=base+" [BUKA BLACKLIST - PANTAU MERAMBAT]"
    return base
def resolve_global_key(pair):
    if pair in GLOBAL_ALIAS: return GLOBAL_ALIAS[pair]
    return pair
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
        age=now_ts-e.get("ts",0); diff=abs(age-target_age)
        if diff<best_diff: best_diff=diff; best=e
    if best is None or best_diff>target_age*0.5: return None
    return best
def send_tele(msg):
    print(msg)
    if not TELE_TOKEN or not TELE_CHAT_ID:
        print("ERR TELE: TELE_TOKEN / TELE_CHAT_ID belum disetel!")
        return False
    chunks=[]
    tmp=msg
    while len(tmp) > 3800:
        cut_at=tmp.rfind("\n", 0, 3800)
        if cut_at==-1: cut_at=3800
        chunks.append(tmp[:cut_at]); tmp=tmp[cut_at:]
    chunks.append(tmp)
    all_ok=True
    for i,ch in enumerate(chunks):
        text=ch if len(chunks)==1 else f"[Part {i+1}/{len(chunks)}]\n{ch}"
        try:
            resp=requests.post(f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage",json={"chat_id":TELE_CHAT_ID,"text":text},timeout=20)
            if resp.status_code!=200 or not resp.json().get("ok",False):
                all_ok=False; print(f"ERR TELE RESPONSE: HTTP {resp.status_code} {resp.text[:300]}")
        except Exception as e:
            all_ok=False; print(f"ERR TELE: {e}")
        time.sleep(1)
    return all_ok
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
    vals={}; prices={}; has_global=set(); ex_count={}; seen_sources={}
    def upd(sym, val, name, usd_price=None):
        try: val=float(val)
        except: return
        if val>100 or val<-50: return
        key=str(sym).lower()+'_idr'
        if key in NO_GLOBAL_TICKERS: return
        used=seen_sources.setdefault(key,set())
        if name in used: return
        used.add(name)
        has_global.add(key); vals.setdefault(key, []).append(val); ex_count[key]=len(used)
        if usd_price is not None:
            try: prices.setdefault(key, []).append(float(usd_price))
            except: pass
        if key=='act_idr':
            has_global.add('actsol_idr'); vals.setdefault('actsol_idr', []).append(val); ex_count['actsol_idr']=ex_count.get('actsol_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('actsol_idr', []).append(float(usd_price))
                except: pass
        if key=='actsol_idr':
            has_global.add('act_idr'); vals.setdefault('act_idr', []).append(val); ex_count['act_idr']=ex_count.get('act_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('act_idr', []).append(float(usd_price))
                except: pass
        if key=='troll_idr':
            has_global.add('trollsol_idr'); vals.setdefault('trollsol_idr', []).append(val); ex_count['trollsol_idr']=ex_count.get('trollsol_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('trollsol_idr', []).append(float(usd_price))
                except: pass
        if key=='trollsol_idr':
            has_global.add('troll_idr'); vals.setdefault('troll_idr', []).append(val); ex_count['troll_idr']=ex_count.get('troll_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('troll_idr', []).append(float(usd_price))
                except: pass
        if key=='jelly_idr':
            has_global.add('jellyjelly_idr'); vals.setdefault('jellyjelly_idr', []).append(val); ex_count['jellyjelly_idr']=ex_count.get('jellyjelly_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('jellyjelly_idr', []).append(float(usd_price))
                except: pass
        if key=='jellyjelly_idr':
            has_global.add('jelly_idr'); vals.setdefault('jelly_idr', []).append(val); ex_count['jelly_idr']=ex_count.get('jelly_idr',0)+1
            if usd_price is not None:
                try: prices.setdefault('jelly_idr', []).append(float(usd_price))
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
    try:
        j=requests.get("https://api.htx.com/market/tickers",timeout=6,headers=h).json()
        for x in (j.get('data',[]) if isinstance(j,dict) else []):
            if isinstance(x,dict) and x.get('symbol','').endswith('usdt'):
                sym=x['symbol'].replace('usdt','').upper()
                try:
                    close=float(x.get('close',0)); open24=float(x.get('open',0) or 0)
                    if open24>0 and close>0: upd(sym, (close-open24)/open24*100, "HTX", close)
                except: pass
    except Exception as e: print(f"ERR HTX: {e}")
    try:
        j=requests.get("https://api.crypto.com/exchange/v1/public/get-tickers?instrument_name=ALL",timeout=6,headers=h).json()
        rows=j.get("result",{}).get("data",[]) if isinstance(j,dict) else []
        for x in (rows if isinstance(rows,list) else []):
            if not isinstance(x,dict): continue
            inst=str(x.get("i",x.get("instrument_name",""))).upper()
            if not inst.endswith("_USDT"): continue
            sym=inst[:-5]
            try:
                last=float(x.get("c",x.get("a",0)) or 0); open24=float(x.get("o",0) or 0)
                if last>0 and open24>0: upd(sym,(last-open24)/open24*100,"CRYPTOCOM",last)
            except: pass
    except Exception as e: print(f"ERR CRYPTO.COM: {e}")
    try:
        requests.get("https://api.kraken.com/0/public/Ticker?pair=XBTUSD,ETHUSD,SOLUSD,ACTUSD",timeout=6,headers=h)
    except Exception as e: print(f"ERR KRAKEN: {e}")
    g={}; gprice={}; gsrc={}; gex={}
    for k,v in vals.items():
        if v: g[k]=statistics.median(v); gsrc[k]="MEDIAN"; gex[k]=ex_count.get(k,0)
        if prices.get(k): gprice[k]=statistics.median(prices[k])
    return g, gsrc, gprice, has_global, gex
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
    now=datetime.now(WIB).strftime("%H:%M:%S WIB"); now_ts=int(time.time())
    vol_hist=load_json(VOL_FILE); price_hist=load_json(PRICE_FILE); oi_hist=load_json(OI_FILE); global_hist=load_json(GLOBAL_FILE)
    new_vol={}; new_price={}; new_oi={}; new_global={}
    tickers=get_tickers(); gdata, gsrc, gprice, has_global, gex = get_global()
    oi_data, mcap_chg_data = get_oi_mcap()
    tier_gas=[]; tier_pumpcepet=[]; tier_global=[]; tier_indo=[]; tier_bahaya=[]; tier_bahaya_koreksi=[]
    tier_gap0=[]; tier_gap1b=[]; tier_telat=[]
    tier_breakout=[]; tier_breakout_ext=[]; tier_trend_grind=[]; tier_radar=[]; tier_radar_classic=[]; tier_oi=[]; tier_lead=[]; tier_watch=[]; tier_divergensi=[]; tier_pump_lanjutan=[]; tier_volglobal=[]; tier_trending=[]; tier_global_radar=[]; tier_merambat=[]; tier_pump_explosive=[]; tier_pre_run=[]
    top_lead=[]; top_other=[]; top_merambat=[]
    USD_IDR=16500
    try:
        j=requests.get("https://indodax.com/api/tickers", timeout=10).json()
        tk=j.get('tickers',{}) if isinstance(j,dict) else {}
        if 'usdt_idr' in tk and float(tk['usdt_idr'].get('last',0))>0: USD_IDR=float(tk['usdt_idr']['last'])
    except Exception as e: print(f"ERR USD_IDR: {e}")
    for k,v in gprice.items():
        gh=[e for e in (global_hist.get(k,[]) if isinstance(global_hist.get(k,[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        gh.append({"ts": now_ts, "price": float(v)}); new_global[k]=gh
    for t in tickers:
        sym=t['sym']; price=t['last']; low=t['low']; high=t['high']; naik=t['naik']; pos=t['pos']; vol=t['vol']
        gkey = resolve_global_key(t['pair'])
        gkey_use = gkey if gkey in gdata else t['pair']
        if gkey_use not in gdata and t['pair'].endswith('sol_idr'):
            stripped = t['pair'].replace('sol_idr','_idr')
            if stripped in gdata: gkey_use = stripped
        if gkey_use not in gdata and t['pair'] in GLOBAL_ALIAS:
            alt = GLOBAL_ALIAS[t['pair']]
            if alt in gdata: gkey_use = alt
        if t['pair'] in NO_GLOBAL_TICKERS:
            has_g=False; gp=0; gname="-"; gp_txt="Global - [NO GLOBAL]"; cur_gprice=0; g_chg_15m=0; g_chg_60m=0; premium=999; prem_txt="Prem - [NO GLOBAL]"
        else:
            gp=gdata.get(gkey_use,0); gname=gsrc.get(gkey_use,"-")
            n_ex=gex.get(gkey_use,0)
            if n_ex<=1: gname="1 EX DOANG"
            else: gname=f"MEDIAN {n_ex}/10 EX"
            gp_txt=f"Global {gp:.1f}% [{gname}]"
            has_g = gkey_use in has_global
            ghist=[e for e in (global_hist.get(gkey_use,[]) if isinstance(global_hist.get(gkey_use,[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
            if not ghist: ghist=[e for e in (global_hist.get(t['pair'],[]) if isinstance(global_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
            g15=get_closest(ghist, now_ts, 15*60); g60=get_closest(ghist, now_ts, 60*60)
            cur_gprice=float(gprice.get(gkey_use,0)) if gkey_use in gprice else (float(gprice.get(t['pair'],0)) if t['pair'] in gprice else 0)
            g_chg_15m = ((cur_gprice - g15.get("price",cur_gprice))/g15.get("price",cur_gprice)*100) if g15 and g15.get("price",0)>0 and cur_gprice>0 else 0
            g_chg_60m = ((cur_gprice - g60.get("price",cur_gprice))/g60.get("price",cur_gprice)*100) if g60 and g60.get("price",0)>0 and cur_gprice>0 else 0
            if has_g and cur_gprice>0:
                fair=cur_gprice*USD_IDR; premium=(price-fair)/fair*100 if fair>0 else 999
                if premium>100 or premium<-50: premium=999; prem_txt="Prem - [NO GLOBAL]"
                elif premium==999: prem_txt="Prem - [NO GLOBAL]"
                else: prem_txt=f"Prem {premium:.1f}%"
            else:
                premium=999; prem_txt="Prem - [NO GLOBAL]"
                if not has_g: gp_txt="Global - [NO GLOBAL]"
        prem_ok = premium<10
        vol_tipis = vol < 50_000_000
        vol_tipis_txt = "⚠️ VOL TIPIS! WAJIB LIMIT!" if vol_tipis else "VOL OK!"
        phist=[e for e in (price_hist.get(t['pair'],[]) if isinstance(price_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        vhist=[e for e in (vol_hist.get(t['pair'],[]) if isinstance(vol_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        ohist=[e for e in (oi_hist.get(t['pair'],[]) if isinstance(oi_hist.get(t['pair'],[]),list) else []) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        p5=get_closest(phist, now_ts, 5*60); p15=get_closest(phist, now_ts, 15*60); p30=get_closest(phist, now_ts, 30*60); p60=get_closest(phist, now_ts, 60*60); v5=get_closest(vhist, now_ts, 5*60); v60=get_closest(vhist, now_ts, 60*60); o60=get_closest(ohist, now_ts, 60*60)
        chg_5m = ((price - p5.get("price",price))/p5.get("price",price)*100) if p5 and p5.get("price",0)>0 else 0
        chg_15m = ((price - p15.get("price",price))/p15.get("price",price)*100) if p15 and p15.get("price",0)>0 else 0
        chg_30m = ((price - p30.get("price",price))/p30.get("price",price)*100) if p30 and p30.get("price",0)>0 else 0
        chg_60m = ((price - p60.get("price",price))/p60.get("price",price)*100) if p60 and p60.get("price",0)>0 else 0
        vol_delta_1j = (vol - v60.get("vol",0)) if v60 else 0
        vol_share_1j = (vol_delta_1j / vol * 100) if vol>0 and v60 is not None else 0
        vol_delta_5m = max(0, vol - v5.get("vol",vol)) if v5 else 0
        vol_avg_5m = max(0, vol_delta_1j) / 12 if v60 else 0
        vol_surge_5m = (vol_delta_5m >= max(2_000_000, vol_avg_5m * 1.8)) if v5 else False
        cur_oi = oi_data.get(t['pair'],0)
        if cur_oi==0: cur_oi = oi_data.get(gkey_use,0)
        oi_1j_chg = 0; has_oi = cur_oi>0 and o60 is not None and o60.get("oi",0)>0
        if has_oi: oi_1j_chg = (cur_oi - o60.get("oi",0)) / o60.get("oi",1) * 100
        mcap_chg = mcap_chg_data.get(t['pair'],0)
        if mcap_chg==0: mcap_chg = mcap_chg_data.get(gkey_use,0)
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
        harga_low_ratio = (price/low) if low>0 else 1.0
        is_watch_pucuk = (naik >= 15.0 and pos > 80 and chg_15m < 5.0 and vol >= 200_000_000)
        is_pump_explosive = (chg_15m >= 10.0 and naik >= 50.0 and vol >= 100_000_000 and pos >= 70 and not (high>0 and (price/high < 0.85)))
        is_pump_1candle = (chg_15m >= 8.0 and vol >= 300_000_000 and pos >= 60 and naik >= 10.0 and (price/high > 0.85 if high>0 else False) and not is_watch_pucuk and not is_pump_explosive)
        is_bandar_indo_pump = (naik >= 15.0 and gp < 5.0 and (premium > 15 or premium < -20 or not has_g) and vol >= 200_000_000 and pos >= 50 and pos <= 80 and chg_15m > 2.0 and not is_pump_explosive)
        is_pump = is_pump_1candle or is_bandar_indo_pump
        is_trending_global = has_g and (gp>=10.0 or naik>=15.0) and vol>=100_000_000 and pos>=60
        is_trending_indo = (not has_g and naik>=20.0 and pos>=60 and vol>=200_000_000)
        is_trending = is_trending_global or is_trending_indo
        is_breakout_retest = (10.0<=naik<=50.0 and 40<=pos<=75 and vol>=1_000_000_000 and chg_15m>0.5 and not (high>0 and (price/high < 0.85)) and not is_watch_pucuk and not is_pump_explosive)
        is_merambat_asli = (0.3<=chg_15m<=1.5 and 0.6<=chg_30m<=3.0 and 1.0<=chg_60m<=5.0 and vol_share_1j>=2.0 and 0<=naik<=15.0 and 5<=pos<=60 and vol>=80_000_000 and not is_watch_pucuk and not is_pump_explosive and not (high>0 and (price/high < 0.85)) and not (has_g and gp < -5.0))
        is_merambat_loose = (0.3<=chg_15m<=1.5 and 0.6<=chg_30m<=3.0 and 1.0<=chg_60m<=5.0 and 1.0<=vol_share_1j<2.0 and 0<=naik<=15.0 and 5<=pos<=60 and vol>=80_000_000 and not is_watch_pucuk and not is_pump_explosive and not (high>0 and (price/high < 0.85)) and not (has_g and gp < -5.0))
        is_merambat = is_merambat_asli or is_merambat_loose
        is_radar_classic = (3.0<=naik<=10.0 and 20<=pos<=50 and vol>=200_000_000 and 0.2<=chg_15m<=1.0 and chg_60m>1.0 and vol_share_1j>=3.0 and premium<8 and harga_low_ratio<1.07 and not (high>0 and (price/high < 0.85)) and not (has_g and gp < -5.0) and not is_pump_explosive and not is_watch_pucuk)
        is_radar_cepet = (3.0<=naik<=12.0 and 20<=pos<=60 and vol>=200_000_000 and 0.1<=chg_15m<=2.0 and chg_60m>1.5 and vol_share_1j>=3.0 and premium<10 and harga_low_ratio<1.10 and not (high>0 and (price/high < 0.85)) and not (has_g and gp < -5.0) and not is_pump_explosive and not is_watch_pucuk and not is_radar_classic)
        pre_run_naik = (0.3<=chg_5m<=2.5 and 0.5<=chg_15m<=4.0 and 0<=naik<=12.0 and 15<=pos<=75 and vol>=30_000_000 and vol_surge_5m and harga_low_ratio<1.12 and (price/high>0.90 if high>0 else False))
        pre_run_akumulasi = (0.0<=chg_5m<=0.3 and 0.0<=chg_15m<=0.5 and 0<=naik<=12.0 and 5<=pos<=75 and vol>=30_000_000 and vol_delta_5m>=max(2_000_000,vol_avg_5m*1.5) and vol_share_1j>=30.0 and harga_low_ratio<1.08 and (price/high>0.80 if high>0 else False))
        is_pre_run = ((pre_run_naik or pre_run_akumulasi) and not is_watch_pucuk and not is_pump_explosive and not is_merambat and not is_radar_classic and not is_radar_cepet and not (has_g and gp < -5.0))
        entered_any=False
        if is_pre_run:
            entered_any=True
            label_pre = "PRE-RUN NAIK" if pre_run_naik else "PRE-RUN AKUMULASI DIEM"
            tier_pre_run.append((vol_delta_5m/1e6 + chg_5m*10, f"🟢 {label_pre} [STAGE -1]! | {disp(sym)} Rp{fmt(price)} | +5m {chg_5m:.2f}% +15m {chg_15m:.2f}% Naik {naik:.1f}% Pos {pos:.0f}% | Vol 5m {vol_delta_5m/1e6:.1f}Mn Vol 1J {vol_share_1j:.1f}% Total {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | VOLUME MULAI MASUK! WATCH SAJA! TUNGGU KONFIRMASI MERAMBAT! | ENTRY {ent_txt} | CUT {fmt(cut)} | MODAL 200rb!"))
        if is_pump_explosive:
            entered_any=True
            tier_pump_explosive.append((chg_15m+naik, f"🔥 PUMP EXPLOSIVE [STAGE 4 - MELEDAK]! JANGAN KEJAR! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | PUMP VERTIKAL! TUNGGU RETEST! RETEST {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 100rb!"))
            tier_trending.append((chg_15m+naik, f"🔥 PUMP EXPLOSIVE [STAGE 4 - MELEDAK]! JANGAN KEJAR! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | PUMP VERTIKAL! TUNGGU RETEST! RETEST {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 100rb!"))
        if is_merambat:
            entered_any=True
            merambat_cut = min(price*0.97, ent_low*0.97); merambat_tp1 = price*1.10; merambat_tp2 = price*1.25
            label_merambat = "MERAMBAT" if is_merambat_asli else "MERAMBAT LOOSE"
            tier_merambat.append((vol_share_1j+chg_60m, f"🐢 {label_merambat} [STAGE 0 - MERAMBAT]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +30m {chg_30m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | 3x HIJAU KECIL! MERAMBAT PERLAHAN! | ENTRY {ent_txt} | CUT {fmt(merambat_cut)} | TP1 {fmt(merambat_tp1)} TP2 {fmt(merambat_tp2)} | MODAL 200rb!"))
            top_merambat.append((vol_share_1j+chg_60m+50, f"🏆 TOP [MERAMBAT STAGE 0]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(merambat_cut)} | TP1 {fmt(merambat_tp1)} TP2 {fmt(merambat_tp2)} | +15m {chg_15m:.1f}% +30m {chg_30m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% | MODAL 200rb!"))
            top_other.append((vol_share_1j+chg_60m+50, f"🏆 TOP [MERAMBAT STAGE 0]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(merambat_cut)} | TP1 {fmt(merambat_tp1)} TP2 {fmt(merambat_tp2)} | +15m {chg_15m:.1f}% +30m {chg_30m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% | MODAL 200rb!"))
        is_global_radar_running = (has_g and g_chg_15m >= 1.5 and 0<=naik<=10.0 and pos<=70 and premium<20 and vol>=80_000_000 and (price/high>0.85 if high>0 else False) and not is_watch_pucuk and not is_pump_explosive)
        if is_global_radar_running:
            entered_any=True
            gr_cut = price*0.95; gr_tp1 = price*1.10; gr_tp2 = price*1.25
            tier_global_radar.append((g_chg_15m+gp, f"🌍 GLOBAL RADAR RUNNING! | {disp(sym)} Rp{fmt(price)} | Global +15m {g_chg_15m:.1f}%! Global 24J {gp:.1f}%! Global +1J {g_chg_60m:.1f}%! | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | {vol_tipis_txt} | GLOBAL LAGI RUNNING! INDO BELUM IKUT! | ENTRY {fmt(price)} MARKET! | CUT {fmt(gr_cut)} | TP1 {fmt(gr_tp1)} TP2 {fmt(gr_tp2)} | MODAL 200rb!"))
            top_other.append((g_chg_15m+gp+100, f"🏆 TOP [GLOBAL RADAR RUNNING]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(gr_cut)} | TP1 {fmt(gr_tp1)} TP2 {fmt(gr_tp2)} | Global +15m {g_chg_15m:.1f}% 24J {gp:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!"))
        if is_watch_pucuk and not is_pump and not is_pump_explosive:
            entered_any=True
            tier_trending.append((naik, f"👀 WATCH PUCUK [STAGE 5 - PUCUK]! JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | UDAH DI PUCUK! +15m LEMES! TUNGGU RETEST! | ENTRY {fmt(price*0.90)} | CUT {fmt(price*0.85)} | MODAL 100rb!"))
        if is_pump:
            entered_any=True
            pump_cut = price * 0.97; pump_tp1 = price * 1.08; pump_tp2 = price * 1.15
            label_pump = "PUMP 1 CANDLE" if is_pump_1candle else "BANDAR INDO PUMP"
            tier_trending.append((9999, f"🔥 {label_pump} [STAGE 4 - PANAS]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% {prem_txt} | PUMP VERTIKAL! | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(pump_cut)} | TP1 {fmt(pump_tp1)} TP2 {fmt(pump_tp2)} | MODAL 100rb!"))
        if is_trending and not is_pump and not is_watch_pucuk and not is_pump_explosive and not is_breakout_retest:
            entered_any=True
            tier_trending.append((gp+naik, f"🔥 WATCH TRENDING [STAGE 4 - PANAS]! JANGAN KEJAR! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | UDAH PUMP! TUNGGU RETEST! RETEST {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 200rb!"))
        is_dead_cat = (high>0 and (price/high < 0.85))
        is_global_jeblok = has_g and gp < -5.0
        is_radar = is_radar_classic or is_radar_cepet
        is_radar_old = (5.0<=naik<=25.0 and 30<=pos<=80 and vol>=200_000_000 and chg_15m>0.0 and chg_60m>1.5 and vol_share_1j>=3.0 and not is_dead_cat and not is_global_jeblok and not is_pump and not is_watch_pucuk and not is_pump_explosive)
        is_telat = (is_radar_old and not is_radar and not is_watch_pucuk and not is_pump and not is_pump_explosive)
        if is_telat:
            entered_any=True
            tier_telat.append(f"⚠️ WATCH TELAT! KETINGGALAN! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Harga/Low {harga_low_ratio:.3f}x | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH NAIK! KETINGGALAN! TUNGGU RETEST! | ENTRY {fmt(price*0.90)}-{fmt(price*0.95)} OB | CUT {fmt(price*0.85)} | TP {fmt(price*1.10)} | MODAL 100rb!")
        is_trend_grind = (10.0<=naik<=60.0 and 75<=pos<=85 and vol>=500_000_000 and chg_15m>0.0 and chg_60m>0.0 and not is_dead_cat and not is_pump and not is_watch_pucuk and not is_pump_explosive)
        is_breakout_ext = (50.0<=naik<=200.0 and 40<=pos<=95 and vol>=500_000_000 and chg_15m>2.0 and -5<=premium<=5 and not is_dead_cat and not is_watch_pucuk and not is_pump_explosive and not is_pump)
        is_momentum_kuat = chg_15m>2.0 and vol>=500_000_000
        calon_bahaya = (pos>80 and naik>15) or (chg_15m<-3.0 and pos>70)
        calon_bahaya_mahal = has_g and 30<premium<100 and naik>10.0 and pos>20
        is_watch_koreksi = (calon_bahaya or calon_bahaya_mahal) and not is_breakout_ext and not is_momentum_kuat and not is_trend_grind and not is_radar and (-3.0<=chg_15m<=2.0) and vol>=200_000_000 and not is_pump and not is_watch_pucuk and not is_pump_explosive
        if is_radar_classic:
            entered_any=True
            radar_cut = price*0.97; radar_tp1 = price*1.10; radar_tp2 = price*1.25
            tier_radar_classic.append((vol_share_1j+chg_60m, f"📡 RADAR CLASSIC [V3.3 - PALING AWAL]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% Harga/Low {harga_low_ratio:.3f}x | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | PALING AWAL! MASIH DI SUNGAI! | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | MODAL 200rb!"))
            top_other.append((vol_share_1j+chg_60m+80, f"🏆 TOP [RADAR CLASSIC V3.3]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Harga/Low {harga_low_ratio:.3f}x | MODAL 200rb!"))
        if is_radar_cepet:
            entered_any=True
            radar_cut = price*0.97; radar_tp1 = price*1.10; radar_tp2 = price*1.25
            tier_radar.append((vol_share_1j+chg_60m, f"📡 RADAR CEPET [V3.6.7 - AWAL TAPI GAK TELAT]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% Vol 1J {vol_share_1j:.1f}% Harga/Low {harga_low_ratio:.3f}x | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | AWAL! BELUM TELAT! | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | MODAL 200rb!"))
            top_other.append((vol_share_1j+chg_60m, f"🏆 TOP [RADAR CEPET]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(radar_cut)} | TP1 {fmt(radar_tp1)} TP2 {fmt(radar_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% | MODAL 200rb!"))
        if is_trend_grind:
            entered_any=True
            grind_entry_low = price*0.92; grind_entry_high = price*0.95
            grind_cut = price*0.90; grind_tp1 = price*1.10; grind_tp2 = price*1.25
            tier_trend_grind.append((vol/1e9+naik, f"🌊 TREND GRIND [STAGE 2 - TANGGA]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU RETEST! | ENTRY {fmt(grind_entry_low)}-{fmt(grind_entry_high)} OB | CUT {fmt(grind_cut)} | TP1 {fmt(grind_tp1)} TP2 {fmt(grind_tp2)} | MODAL 200rb!"))
            top_other.append((vol/1e9+naik, f"🏆 TOP [TREND GRIND STAGE 2]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(grind_entry_low)}-{fmt(grind_entry_high)} OB | CUT {fmt(grind_cut)} | TP1 {fmt(grind_tp1)} TP2 {fmt(grind_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_breakout_ext:
            entered_any=True
            ext_cut = price*0.85; ext_tp1 = price*1.45; ext_tp2 = price*2.0
            tier_breakout_ext.append((vol/1e9+naik, f"🚀 BREAKOUT EXT [STAGE 3 - JEBOL]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU RETEST! | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(ext_cut)} | TP1 {fmt(ext_tp1)} TP2 {fmt(ext_tp2)} | MODAL 200rb!"))
            top_other.append((vol/1e9+naik, f"🏆 TOP [BREAKOUT EXT STAGE 3]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(ext_cut)} | TP1 {fmt(ext_tp1)} TP2 {fmt(ext_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_watch_koreksi:
            entered_any=True
            tier_bahaya_koreksi.append(f"⚠️ WATCH KOREKSI! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | UDAH TINGGI! TUNGGU 1 CANDLE! | ENTRY {fmt(price*0.90)} | CUT {fmt(price*0.85)} | TP {fmt(price*1.20)} | MODAL 200rb!")
        is_bahaya_beneran = (calon_bahaya and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar and not is_pump and not is_watch_pucuk and not is_pump_explosive and not is_trending)
        is_bahaya_mahal = (calon_bahaya_mahal and not is_breakout_ext and not is_momentum_kuat and not is_watch_koreksi and not is_trend_grind and not is_radar and not is_pump and not is_watch_pucuk and not is_pump_explosive and not is_trending)
        if is_bahaya_beneran or is_bahaya_mahal:
            entered_any=True
            if is_bahaya_mahal and not is_bahaya_beneran:
                tier_bahaya.append(f"⛔ PUMP BAHAYA - MAHAL! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | INDO MAHAL {premium:.0f}%! JANGAN BELI!")
            else:
                tier_bahaya.append(f"⛔ PUMP BAHAYA - PUCUK! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | UDAH PUMP! JANGAN KEJAR!")
        is_catch_all = (naik>=20.0 and pos>=60 and vol>=200_000_000 and not entered_any and not is_dead_cat)
        if is_catch_all:
            entered_any=True
            tier_trending.append((naik, f"🔥 WATCH NAIK TERUS [STAGE 4 - CATCH-ALL]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Harga/Low {harga_low_ratio:.3f}x | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | NAIK TERUS! JANGAN KEJAR! TUNGGU RETEST! | ENTRY {fmt(price*0.85)}-{fmt(price*0.90)} OB | CUT {fmt(price*0.82)} | TP {fmt(price*1.10)} | MODAL 100rb!"))
        lead_momentum_ok = (chg_15m >= -3.0 and chg_60m >= -3.0)
        is_lead_a = has_g and gp>=12.0 and gap>5.0 and 0<=naik<=6.0 and pos<=50 and prem_ok and vol>=20_000_000 and not is_dead_cat and lead_momentum_ok and not is_pump_explosive
        is_lead_b = has_g and gp>=5.0 and gap>=1.5 and 0<=naik<=6.0 and pos<=50 and prem_ok and vol>=20_000_000 and not is_dead_cat and lead_momentum_ok and not is_pump_explosive
        is_lead_bagus = has_g and 4<=gp<=8 and 2<=gap<=4.5 and 1.5<=naik<=3.5 and 25<=pos<=45 and vol>=20_000_000 and not is_dead_cat and lead_momentum_ok and prem_ok and not is_pump_explosive
        if is_lead_a or is_lead_b:
            tier_label = "A-KUAT" if is_lead_a else "B-PRIORITY"
            if is_lead_bagus: tier_label = "BAGUS - AZTEC PATTERN"
            lead_cut = price*0.95; lead_tp1 = price*1.10; lead_tp2 = price*1.25
            score_lead = gp + gap
            if not is_lead_bagus: score_lead = score_lead - 100
            lead_entry_txt = f"{fmt(price)} LIMIT! {vol_tipis_txt}" if vol_tipis else f"{fmt(price)} MARKET!"
            tier_lead.append((score_lead, f"🌍 GLOBAL LEAD [{tier_label}]! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% [{gname}] GAP {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | {vol_tipis_txt} | ENTRY {lead_entry_txt} | CUT {fmt(lead_cut)} | TP1 {fmt(lead_tp1)} TP2 {fmt(lead_tp2)} | MODAL 200rb!"))
            top_lead.append((score_lead, f"🏆 TOP [GLOBAL LEAD]! | {disp(sym)} Rp{fmt(price)} | ENTRY {lead_entry_txt} | CUT {fmt(lead_cut)} | TP1 {fmt(lead_tp1)} TP2 {fmt(lead_tp2)} | Global {gp:.1f}% GAP {gap:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!"))
        if has_g and gap>2.0 and vol>=100_000_000 and naik<5.0 and pos<60 and not is_dead_cat and not is_pump_explosive:
            tier_gap0.append((gap, f"💥 TIER 0 GAP! | {disp(sym)} Rp{fmt(price)} | GAP {gap:.1f}% | ENTRY {fmt(ent_low)}-{fmt(ent_high)} OB | Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
        if has_g and gap>2.0 and gp>=3.0 and 2.0<=naik<=8.0 and vol>=150_000_000 and prem_ok and not is_dead_cat and not is_pump_explosive:
            tier_gap1b.append((gap, f"🚀 TIER 1B GAP! | {disp(sym)} Rp{fmt(price)} | GAP {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% [{gname}] | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
        if is_breakout_retest:
            br_cut = price*0.95; br_tp1 = price*1.10; br_tp2 = price*1.25
            score_br = vol/1e9 + naik
            tier_breakout.append((score_br, f"🚀 BREAKOUT RETEST [STAGE 3 - JEBOL]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} BREAKOUT | CUT {fmt(br_cut)} | TP1 {fmt(br_tp1)} TP2 {fmt(br_tp2)} | MODAL 200rb!"))
            top_other.append((score_br, f"🏆 TOP [BREAKOUT STAGE 3]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} BREAKOUT | CUT {fmt(br_cut)} | TP1 {fmt(br_tp1)} TP2 {fmt(br_tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        anti_telat = chg_15m>0.5 and chg_60m>-2.0 and (price/high>0.80 if high>0 else False)
        base_ok = 0<=naik<=30.0 and pos<=70 and vol>=500_000_000 and premium<15
        is_oi_real = has_oi and oi_1j_chg>3.0 and anti_telat and base_ok and not is_dead_cat and not is_pump_explosive
        is_volglobal = (not has_oi) and vol_share_1j>=5.0 and has_g and gp>=2.0 and anti_telat and base_ok and not is_dead_cat and not is_pump_explosive
        if is_oi_real:
            oi_cut = price*0.95; oi_tp1 = price*1.10; oi_tp2 = price*1.25
            score_oi = oi_1j_chg + (gp if has_g else 0) + naik
            tier_oi.append((score_oi, f"🔥 OI REAL! | {disp(sym)} Rp{fmt(price)} | OI +{oi_1j_chg:.1f}% 1J! MCAP {mcap_chg:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% [{gname}] | {prem_txt} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(oi_cut)} | TP1 {fmt(oi_tp1)} TP2 {fmt(oi_tp2)} | MODAL 200rb!"))
            top_other.append((score_oi, f"🏆 TOP [OI REAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(oi_cut)} | TP1 {fmt(oi_tp1)} TP2 {fmt(oi_tp2)} | OI +{oi_1j_chg:.1f}% MCAP {mcap_chg:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        if is_volglobal:
            vg_cut = price*0.95; vg_tp1 = price*1.10; vg_tp2 = price*1.25
            score_vg = vol_share_1j + (gp if has_g else 0) + naik
            tier_volglobal.append((score_vg, f"🔥 VOL+GLOBAL! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}%! Global {gp:.1f}% [{gname}] | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(vg_cut)} | TP1 {fmt(vg_tp1)} TP2 {fmt(vg_tp2)} | MODAL 200rb!"))
            top_other.append((score_vg, f"🏆 TOP [VOL+GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(vg_cut)} | TP1 {fmt(vg_tp1)} TP2 {fmt(vg_tp2)} | Vol 1J {vol_share_1j:.1f}% Global {gp:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!"))
        is_indo_lead_watch = has_g and 30<premium<100 and 0<=naik<=10.0 and pos<20 and chg_15m>=-2.0 and vol>=30_000_000 and not is_pump_explosive
        is_pump_lanjutan = (30.0<=naik<=60.0 and 40<=pos<=70 and 20_000_000<=vol<=200_000_000 and (premium<-20 or premium>30) and -3.0<=chg_15m<=1.0 and not is_pump_explosive)
        if is_indo_lead_watch:
            tier_watch.append(f"👀 WATCH INDO LEAD! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL! WATCH! Tunggu +15m >0,5% baru masuk! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} | MODAL 200rb!")
        if is_global_jeblok and 0<=naik<=10.0 and vol>=200_000_000 and not is_pump_explosive:
            indo_label = "INDO FLAT!" if naik==0 else "INDO NAIK!"
            tier_divergensi.append(f"⚠️ WATCH DIVERGENSI! | {disp(sym)} Rp{fmt(price)} | {indo_label} Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {indo_label} GLOBAL JEBLOK {gp:.1f}%! JANGAN BELI! TUNGGU GLOBAL PANTUL! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} | MODAL 200rb!")
        if is_pump_lanjutan:
            pl_cut = price*0.93; pl_tp1 = price*1.15
            tier_pump_lanjutan.append(f"👀 WATCH PUMP LANJUTAN! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {vol_tipis_txt} | TUNGGU +15m >0,5% BARU MASUK! | ENTRY {fmt(price)} | CUT {fmt(pl_cut)} | TP1 {fmt(pl_tp1)} | MODAL 200rb!")
        score_gas = vol_share_1j
        gas_hist_ok = True if (p15 is None or p60 is None) else (abs(chg_15m)<1.5 and abs(chg_60m)<2.0)
        if 0<=naik<=4.0 and 5<=pos<=35 and gas_hist_ok and vol>=80_000_000 and vol_share_1j>=2.0 and chg_15m>=0.0 and chg_60m>0.2 and not is_dead_cat and not is_global_jeblok and not is_pump_explosive:
            tier_gas.append((score_gas, f"⛽ GAS AWAL [STAGE 0 - MERAMBAT]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_gas, f"🏆 TOP [GAS AWAL STAGE 0]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | MODAL 200rb!"))
        if 0<=naik<=5.0 and 5<=pos<=45 and vol>=150_000_000 and vol_share_1j>=3.0 and not is_dead_cat and not is_global_jeblok and not is_pump_explosive:
            score_pump = vol_share_1j
            tier_pumpcepet.append((score_pump, f"🚀 PUMP CEPET [STAGE 1-2]! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_pump, f"🏆 TOP [PUMP CEPET]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn (1J {vol_share_1j:.1f}%) | {gp_txt} | MODAL 200rb!"))
        is_indo_a = vol>=150_000_000 and 0<=naik<=3.0 and 15<=pos<=45 and not is_pump_explosive
        is_indo_b = vol>=300_000_000 and 0<=naik<=5.0 and 10<=pos<=50 and not is_pump_explosive
        if (is_indo_a or is_indo_b) and not is_dead_cat and not is_global_jeblok:
            tipe="A-MELEDAK" if is_indo_a else "B-GEDE"
            score_indo = vol_share_1j
            tier_indo.append((score_indo, f"👑 BANDAR INDO [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_indo, f"🏆 TOP [BANDAR INDO]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
        is_global_a = has_g and gp>=3.0 and 0.3<=naik<=5.0 and pos<=45 and vol>=150_000_000 and prem_ok and not is_pump_explosive
        is_global_b = has_g and gp>=5.0 and 0<=naik<=5.0 and pos<=45 and vol>=80_000_000 and prem_ok and not is_pump_explosive
        is_global_c = has_g and gp>=2.0 and 0<=naik<=3.0 and pos<=30 and vol>=200_000_000 and prem_ok and not is_pump_explosive
        if (is_global_a or is_global_b or is_global_c) and not is_dead_cat and not is_global_jeblok:
            tipe="A-GLOBAL" if is_global_a else ("B-GLOBAL" if is_global_b else "C-GLOBAL")
            score_global = gp + vol_share_1j
            tier_global.append((score_global, f"🌍 BULLISH GLOBAL [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!"))
            top_other.append((score_global, f"🏆 TOP [BULLISH GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!"))
    save_json(VOL_FILE, new_vol); save_json(PRICE_FILE, new_price); save_json(OI_FILE, new_oi); save_json(GLOBAL_FILE, new_global)
    def srt(lst): return [x[1] for x in sorted(lst, key=lambda y: y[0], reverse=True)]
    tier_gas_sorted=srt(tier_gas); tier_pump_sorted=srt(tier_pumpcepet); tier_indo_sorted=srt(tier_indo); tier_global_sorted=srt(tier_global)
    tier_gap0_sorted=srt(tier_gap0); tier_gap1b_sorted=srt(tier_gap1b)
    tier_breakout_sorted=srt(tier_breakout); tier_breakout_ext_sorted=srt(tier_breakout_ext); tier_trend_sorted=srt(tier_trend_grind); tier_radar_sorted=srt(tier_radar); tier_radar_classic_sorted=srt(tier_radar_classic); tier_oi_sorted=srt(tier_oi); tier_volglobal_sorted=srt(tier_volglobal); tier_lead_sorted=srt(tier_lead); tier_trending_sorted=srt(tier_trending); tier_global_radar_sorted=srt(tier_global_radar); tier_merambat_sorted=srt(tier_merambat); tier_pump_explosive_sorted=srt(tier_pump_explosive); tier_pre_run_sorted=srt(tier_pre_run)
    top_lead_sorted=srt(top_lead); top_other_sorted=srt(top_other); top_merambat_sorted=srt(top_merambat)
    top_5=[]; seen=set()
    for line in top_merambat_sorted + top_lead_sorted + top_other_sorted:
        try: sym_part=line.split("|")[1].strip().split(" ")[0]
        except: sym_part=line
        if sym_part not in seen: seen.add(sym_part); top_5.append(line)
        if len(top_5)>=5: break
    n_lead_top = sum(1 for l in top_5 if "TOP [GLOBAL LEAD" in l)
    n_merambat_top = sum(1 for l in top_5 if "TOP [MERAMBAT" in l)
    n_other = len(top_5) - n_lead_top - n_merambat_top
    koins_warn = " ⚠️ KOINS TURUN! CEK API!" if len(tickers)<170 else ""
    msg=f"=== V50.0 FIX v3.7.6 - BASE V3.7.5 + PRE-RUN + GLOBAL 10EX + TELE FIX! {now} - {len(tickers)} KOINS{koins_warn} ===\n"
    msg+=f"🏆 TOP 5 [{n_merambat_top} MERAMBAT + {n_lead_top} LEAD + {n_other} LAIN] - Harga scan {now}! Cek App! STAGE 0-2 ONLY!:\n"+("\n".join(top_5) if top_5 else "Belum ada TOP 5!")+"\n\n"
    msg+=f"🟢 PRE-RUN RADAR [MAX 5 - STAGE -1]:\n"+("\n".join(tier_pre_run_sorted[:5]) if tier_pre_run_sorted else "Belum ada PRE-RUN!")+"\n\n"
    msg+=f"🐢 MERAMBAT [MAX 5 - STAGE 0]:\n"+("\n".join(tier_merambat_sorted[:5]) if tier_merambat_sorted else "Gak ada MERAMBAT!")+"\n\n"
    msg+=f"🌍 GLOBAL RADAR RUNNING [MAX 5]:\n"+("\n".join(tier_global_radar_sorted[:5]) if tier_global_radar_sorted else "Gak ada GLOBAL RADAR!")+"\n\n"
    msg+=f"🌍 GLOBAL LEAD [MAX 5]:\n"+("\n".join(tier_lead_sorted[:5]) if tier_lead_sorted else "Gak ada GLOBAL LEAD!")+"\n\n"
    msg+=f"🔥 PUMP + TRENDING + NAIK TERUS [MAX 5 - STAGE 4-5]:\n"+("\n".join(tier_trending_sorted[:5]) if tier_trending_sorted else "Gak ada TRENDING!")+"\n\n"
    msg+=f"🔥 PUMP EXPLOSIVE [MAX 5 - JANGAN KEJAR!]:\n"+("\n".join(tier_pump_explosive_sorted[:5]) if tier_pump_explosive_sorted else "Gak ada PUMP EXPLOSIVE!")+"\n\n"
    msg+=f"📡 RADAR CLASSIC [MAX 5 - V3.3 PALING AWAL]:\n"+("\n".join(tier_radar_classic_sorted[:5]) if tier_radar_classic_sorted else "Belum ada RADAR CLASSIC!")+"\n\n"
    msg+=f"📡 RADAR CEPET [MAX 5 - V3.6.7 AWAL TAPI GAK TELAT]:\n"+("\n".join(tier_radar_sorted[:5]) if tier_radar_sorted else "Belum ada RADAR CEPET!")+"\n\n"
    msg+=f"⚠️ WATCH TELAT [MAX 5]:\n"+("\n".join(tier_telat[:5]) if tier_telat else "Gak ada TELAT!")+"\n\n"
    msg+=f"🌊 TREND GRIND [MAX 5 - STAGE 2]:\n"+("\n".join(tier_trend_sorted[:5]) if tier_trend_sorted else "Belum ada TREND GRIND!")+"\n\n"
    msg+=f"⚠️ WATCH KOREKSI [MAX 5]:\n"+("\n".join(tier_bahaya_koreksi[:5]) if tier_bahaya_koreksi else "Gak ada WATCH KOREKSI!")+"\n\n"
    msg+=f"⚠️ WATCH DIVERGENSI [MAX 5]:\n"+("\n".join(tier_divergensi[:5]) if tier_divergensi else "Gak ada DIVERGENSI!")+"\n\n"
    msg+=f"👀 WATCH INDO LEAD [MAX 5]:\n"+("\n".join(tier_watch[:5]) if tier_watch else "Gak ada WATCH!")+"\n\n"
    msg+=f"👀 WATCH PUMP LANJUTAN [MAX 5]:\n"+("\n".join(tier_pump_lanjutan[:5]) if tier_pump_lanjutan else "Gak ada PUMP LANJUTAN!")+"\n\n"
    msg+=f"⛽ GAS AWAL [MAX 5 - STAGE 0]:\n"+("\n".join(tier_gas_sorted[:5]) if tier_gas_sorted else "Belum ada GAS AWAL!")+"\n\n"
    msg+=f"🚀 PUMP CEPET [MAX 5 - STAGE 1-2]:\n"+("\n".join(tier_pump_sorted[:5]) if tier_pump_sorted else "Belum ada PUMP CEPET!")+"\n\n"
    msg+=f"🌍 BULLISH GLOBAL [MAX 5]:\n"+("\n".join(tier_global_sorted[:5]) if tier_global_sorted else "Belum ada BULLISH GLOBAL!")+"\n\n"
    msg+=f"👑 BANDAR INDO [MAX 5]:\n"+("\n".join(tier_indo_sorted[:5]) if tier_indo_sorted else "Belum ada BANDAR INDO!")+"\n\n"
    msg+=f"💥 GAP 0 [MAX 5]:\n"+("\n".join(tier_gap0_sorted[:5]) if tier_gap0_sorted else "Belum ada GAP!")+"\n\n"
    msg+=f"🚀 GAP 1B [MAX 5]:\n"+("\n".join(tier_gap1b_sorted[:5]) if tier_gap1b_sorted else "Tidak ada")+"\n\n"
    msg+=f"🚀 BREAKOUT [MAX 5 - STAGE 3]:\n"+("\n".join(tier_breakout_sorted[:5]) if tier_breakout_sorted else "Belum ada BREAKOUT!")+"\n\n"
    msg+=f"🚀 BREAKOUT EXT [MAX 5 - STAGE 3]:\n"+("\n".join(tier_breakout_ext_sorted[:5]) if tier_breakout_ext_sorted else "Belum ada BREAKOUT EXT!")+"\n\n"
    msg+=f"🔥 OI REAL [MAX 5]:\n"+("\n".join(tier_oi_sorted[:5]) if tier_oi_sorted else "Belum ada OI REAL!")+"\n\n"
    msg+=f"🔥 VOL+GLOBAL [MAX 5]:\n"+("\n".join(tier_volglobal_sorted[:5]) if tier_volglobal_sorted else "Belum ada VOL+GLOBAL!")+"\n\n"
    msg+=f"⛔ PUMP BAHAYA [MAX 5]:\n"+("\n".join(tier_bahaya[:5]) if tier_bahaya else "Gak ada pump bahaya!")+"\n\n"
    msg+=f"📌 V3.7.6 FIXED! BASE V3.7.5! PRE-RUN STAGE -1 GENERIC! GLOBAL 10EX! CATCH-ALL! RADAR 2 LAPIS! PEPE DIBUKA! TOP MERAMBAT NO.1! AVA NO GLOBAL! MARSCOIN GAK DI BLACKLIST! PUMP EXPLOSIVE! TELE SPLIT! Harga scan {now}! Cek App! Cron 5 menit! Vol <15Mn ke-filter!\n"
    return msg
def should_send(msg):
    urgent_markers=(
        "🔥 PUMP 1 CANDLE [", "🔥 BANDAR INDO PUMP [",
        "🌍 GLOBAL RADAR RUNNING! |", "🐢 MERAMBAT [", "🐢 MERAMBAT LOOSE [",
        "📡 RADAR CLASSIC [", "📡 RADAR CEPET [", "🔥 PUMP EXPLOSIVE ["
    )
    if any(line.startswith(urgent_markers) and " | " in line for line in msg.splitlines()): return True
    try:
        with open(LAST_SEND_FILE) as f: last=json.load(f).get("ts",0)
    except: last=0
    return (int(time.time())-last>=300)
def mark_sent():
    try:
        with open(LAST_SEND_FILE,"w") as f: json.dump({"ts":int(time.time())},f)
    except Exception as e: print(f"ERR SAVE LAST SEND: {e}")
if __name__=="__main__":
    m=scan()
    if should_send(m):
        if send_tele(m): mark_sent()
    else:
        print("SKIP TELE - Anti-Spam! Baru <5 menit! History tetep ke-save!"); print(m)
