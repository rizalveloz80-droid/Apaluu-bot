```python
=== V51.7 FULL - NEO DIBUKA + POLA GALA + AKUM BANDAR ===
import requests, os, json, time, statistics
from datetime import datetime
import pytz
TELE_TOKEN=os.getenv('TELE_TOKEN'); TELE_CHAT_ID=os.getenv('TELE_CHAT_ID') or os.getenv('CHAT_ID'); WIB=pytz.timezone('Asia/Jakarta')
HOLD_LIST={'btc_idr','qnt_idr','aih_idr','mct_idr','onl_idr'}
BLACKLIST={
    'usdt_idr','usdc_idr','dai_idr','busd_idr','usde_idr','paxg_idr','xaut_idr','xaus_idr','eurc_idr','usdp_idr','tusd_idr','gusd_idr','usdd_idr','wbtc_idr','weth_idr','weur_idr',
    'btc_idr','eth_idr','bnb_idr','sol_idr','xrp_idr','ada_idr','doge_idr','trx_idr','dot_idr','matic_idr','avax_idr','link_idr','ltc_idr','bch_idr','etc_idr','xlm_idr','uni_idr',
    'lunc_idr','ftt_idr','ustc_idr','luna2_idr','btt_idr','bttc_idr','dgb_idr','qtum_idr','zrx_idr','omg_idr','bat_idr','iost_idr','sc_idr','zcash_idr','dash_idr','xem_idr','bcd_idr','bcha_idr',
    'shib_idr','floki_idr','bonk_idr','wif_idr','ern_idr',
    'ondo_idr','hot_idr','sui_idr','cjl_idr','bome_idr','nom_idr','mpro_idr','amp_idr','unmd_idr','kdag_idr',
    'bsv_idr','vet_idr','fil_idr','eos_idr','xtz_idr','aave_idr','comp_idr','mkr_idr','snx_idr','yfi_idr','mana_idr','axs_idr','slp_idr',
    'flow_idr','icp_idr','near_idr','egld_idr','hbar_idr','ftm_idr','one_idr','klay_idr','celo_idr','rvn_idr',
    'ena_idr','hype_idr','pengu_idr','fanc_idr','mog_idr','msftx_idr',
    'indr_idr',
}
PEPE_OPEN={'PEPE'}; WATCH_ONLY={'LUNA','NEO'}; NO_GLOBAL_TICKERS={'ava_idr'}; INDO_ONLY={'CST','DRX','AVA'}
GLOBAL_ALIAS={'actsol_idr':'act_idr','trollsol_idr':'troll_idr','sonic_idr':'s_idr','showtoken2_idr':'show_idr','s_idr':'s_idr','pol_idr':'pol_idr','jellyjelly_idr':'jelly_idr','jelly_idr':'jellyjelly_idr','galagames_idr':'gala_idr'}
DISPLAY_MAP={'ACTSOL':'ACT (ACTSOL)','TROLLSOL':'TROLL (TROLLSOL)','SONIC':'S (SONIC)','SHOWTOKEN2':'SHOW (SHOWTOKEN2)','S':'S','JELLYJELLY':'JELLYJELLY (JELLY)'}
TOKEN_SAHAM={'NVDAX','TSLAX','AAPLX','MSFTX','AMZNX','GOOGLX','METAX'}
VOL_FILE="vol_history.json"; PRICE_FILE="price_history.json"; OI_FILE="oi_history.json"; GLOBAL_FILE="global_history.json"; LAST_SEND_FILE="last_send.json"; PRERUN_FILE="prerun_history.json"; LAST_TIER_FILE="last_tier.json"; FALL_FILE="fall_hist.json"
def fmt(p):
    try: p=float(p)
    except: return "0"
    if p<0.01: return f"{p:.8f}".replace(".",",")
    if p<1: return f"{p:.6f}".replace(".",",")
    if p<1000: return f"{p:.2f}".replace(".",",")
    return f"{p:.0f}"
def disp(sym):
    base=DISPLAY_MAP.get(sym,sym)
    if sym in TOKEN_SAHAM: base+=" [TOKEN SAHAM]"
    if sym in INDO_ONLY: base+=" [INDO-ONLY]"
    if sym in PEPE_OPEN: base+=" [BUKA BLACKLIST - PANTAU MERAMBAT]"
    if sym in WATCH_ONLY: base+=" [WATCH ONLY - RISIKO TINGGI, JANGAN ENTRY OTOMATIS]"
    return base
def load_json(f):
    if os.path.exists(f):
        try:
            d=json.load(open(f)); return d if isinstance(d,dict) else {}
        except Exception as e: print(f"ERR LOAD {f}: {e}"); return {}
    return {}
def save_json(f,d):
    try: json.dump(d,open(f,"w"))
    except Exception as e: print(f"ERR SAVE {f}: {e}")
def get_closest(h,now_ts,target):
    best=None; bd=999999
    if not isinstance(h,list): return None
    for e in h:
        if isinstance(e,dict):
            diff=abs((now_ts-e.get("ts",0))-target)
            if diff<bd: bd=diff; best=e
    return best if best and bd<=target*0.5 else None
def send_tele(msg):
    print(msg)
    if not TELE_TOKEN or not TELE_CHAT_ID: print("ERR TELE belum disetel!"); return False
    chunks=[]; tmp=msg
    while len(tmp)>3800:
        c=tmp.rfind("\n",0,3800); c=3800 if c==-1 else c; chunks.append(tmp[:c]); tmp=tmp[c:]
    chunks.append(tmp); ok=True
    for i,ch in enumerate(chunks):
        text=ch if len(chunks)==1 else f"[Part {i+1}/{len(chunks)}]\n{ch}"
        try:
            r=requests.post(f"https://api.telegram.org/bot{TELE_TOKEN}/sendMessage",json={"chat_id":TELE_CHAT_ID,"text":text},timeout=20)
            if r.status_code!=200 or not r.json().get("ok",False): ok=False; print(f"ERR TELE {r.status_code} {r.text[:300]}")
        except Exception as e: ok=False; print(f"ERR TELE: {e}")
        time.sleep(1)
    return ok
def get_tickers():
    try:
        j=requests.get("https://indodax.com/api/tickers",timeout=15).json(); r=j.get('tickers',{}) if isinstance(j,dict) else {}
    except Exception as e: print(f"ERR INDODAX: {e}"); return []
    out=[]
    for pair,d in r.items():
        if not pair.endswith('_idr') or pair in BLACKLIST or pair in HOLD_LIST: continue
        try:
            if float(d.get('vol_idr',0))<15_000_000: continue
            last=float(d.get('last',0)); low=float(d.get('low',0)); high=float(d.get('high',0)); vol=float(d.get('vol_idr',0))
        except: continue
        if last==0 or low==0 or high==low: continue
        out.append({'pair':pair,'sym':pair.replace('_idr','').upper(),'last':last,'low':low,'high':high,'vol':vol,'pos':(last-low)/(high-low)*100,'naik':(last-low)/low*100})
    return out
```
```python
def get_global():
    vals={}; prices={}; has_global=set(); ex_count={}; seen={}
    def upd(sym,val,name,usd=None):
        try: val=float(val)
        except: return
        if val>100 or val<-50: return
        key=str(sym).lower()+'_idr'
        if key in NO_GLOBAL_TICKERS: return
        used=seen.setdefault(key,set())
        if name in used: return
        used.add(name); has_global.add(key); vals.setdefault(key,[]).append(val); ex_count[key]=len(used)
        if usd is not None:
            try: prices.setdefault(key,[]).append(float(usd))
            except: pass
        for a,b in [('act_idr','actsol_idr'),('actsol_idr','act_idr'),('troll_idr','trollsol_idr'),('trollsol_idr','troll_idr'),('jelly_idr','jellyjelly_idr'),('jellyjelly_idr','jelly_idr')]:
            if key==a:
                has_global.add(b); vals.setdefault(b,[]).append(val); ex_count[b]=ex_count.get(b,0)+1
                if usd is not None:
                    try: prices.setdefault(b,[]).append(float(usd))
                    except: pass
    h={"User-Agent":"Mozilla/5.0"}
    try:
        j=requests.get("https://api.bybit.com/v5/market/tickers?category=spot",timeout=6).json()
        for x in j.get('result',{}).get('list',[]):
            if x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'][:-4],float(x.get('price24hPcnt',0))*100,"BYBIT",x.get('lastPrice'))
                except: pass
    except Exception as e: print("ERR BYBIT",e)
    try:
        j=requests.get("https://api.gateio.ws/api/v4/spot/tickers",timeout=6).json()
        for x in j:
            if x.get('currency_pair','').endswith('_USDT'):
                try: upd(x['currency_pair'][:-5],float(x.get('change_percentage',0)),"GATE",x.get('last'))
                except: pass
    except Exception as e: print("ERR GATE",e)
    try:
        j=requests.get("https://api.kucoin.com/api/v1/market/allTickers",timeout=6).json()
        for x in j.get('data',{}).get('ticker',[]):
            if x.get('symbol','').endswith('-USDT'):
                try: upd(x['symbol'][:-5],float(x.get('changeRate',0))*100,"KUCOIN",x.get('last'))
                except: pass
    except Exception as e: print("ERR KUCOIN",e)
    try:
        j=requests.get("https://api.bitget.com/api/v2/spot/market/tickers",timeout=6).json()
        for x in j.get('data',[]):
            if x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'][:-4],float(x.get('change24h',0)),"BITGET",x.get('lastPr'))
                except: pass
    except Exception as e: print("ERR BITGET",e)
    try:
        j=requests.get("https://api.mexc.com/api/v3/ticker/24hr",timeout=6,headers=h).json()
        for x in j:
            if x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'][:-4],float(x.get('priceChangePercent',0)),"MEXC",x.get('lastPrice'))
                except: pass
    except Exception as e: print("ERR MEXC",e)
    try:
        j=requests.get("https://data-api.binance.vision/api/v3/ticker/24hr",timeout=6,headers=h).json()
        if not isinstance(j,list) or not j: raise ValueError("EMPTY")
        for x in j:
            if x.get('symbol','').endswith('USDT'):
                try: upd(x['symbol'][:-4],float(x.get('priceChangePercent',0)),"BINANCE",x.get('lastPrice'))
                except: pass
    except Exception as e:
        print("ERR BINANCE VISION",e)
        try:
            j=requests.get("https://api.binance.com/api/v3/ticker/24hr",timeout=6,headers=h).json()
            for x in j:
                if x.get('symbol','').endswith('USDT'):
                    try: upd(x['symbol'][:-4],float(x.get('priceChangePercent',0)),"BINANCE",x.get('lastPrice'))
                    except: pass
        except Exception as e2: print("ERR BINANCE2",e2)
    try:
        j=requests.get("https://www.okx.com/api/v5/market/tickers?instType=SPOT",timeout=6,headers=h).json()
        for x in j.get('data',[]):
            if x.get('instId','').endswith('-USDT'):
                try:
                    last=float(x.get('last',0)); o=float(x.get('open24h',0) or 0)
                    if o>0: upd(x['instId'][:-5],(last-o)/o*100,"OKX",last)
                except: pass
    except Exception as e: print("ERR OKX",e)
    try:
        j=requests.get("https://api.coinbase.com/v2/assets/prices?base=USD",timeout=6,headers=h).json()
        for x in j.get('data',[]):
            if x.get('price_percent_change_24h') is not None:
                try: upd(x.get('base',''),float(x['price_percent_change_24h']),"COINBASE",x.get('price'))
                except: pass
    except Exception as e: print("ERR COINBASE",e)
    try:
        j=requests.get("https://api.htx.com/market/tickers",timeout=6,headers=h).json()
        for x in j.get('data',[]):
            if x.get('symbol','').endswith('usdt'):
                try:
                    c=float(x.get('close',0)); o=float(x.get('open',0) or 0)
                    if o>0 and c>0: upd(x['symbol'][:-4].upper(),(c-o)/o*100,"HTX",c)
                except: pass
    except Exception as e: print("ERR HTX",e)
    try:
        j=requests.get("https://api.crypto.com/exchange/v1/public/get-tickers?instrument_name=ALL",timeout=6,headers=h).json()
        for x in j.get("result",{}).get("data",[]):
            inst=str(x.get("i",x.get("instrument_name",""))).upper()
            if not inst.endswith("_USDT"): continue
            try:
                last=float(x.get("c",x.get("a",0)) or 0); o=float(x.get("o",0) or 0)
                if last>0 and o>0: upd(inst[:-5],(last-o)/o*100,"CRYPTOCOM",last)
            except: pass
    except Exception as e: print("ERR CRYPTO.COM",e)
    g={}; gprice={}; gsrc={}; gex={}
    for k,v in vals.items():
        if v: g[k]=statistics.median(v); gsrc[k]="MEDIAN"; gex[k]=ex_count.get(k,0)
        if prices.get(k): gprice[k]=statistics.median(prices[k])
    return g,gsrc,gprice,has_global,gex
def get_oi_mcap():
    oi={}; mcap={}
    try:
        j=requests.get("https://api.bybit.com/v5/market/tickers?category=linear",timeout=8).json()
        for x in j.get('result',{}).get('list',[]):
            if x.get('symbol','').endswith('USDT'):
                try:
                    v=float(x.get('openInterest',0) or 0)
                    if v>0: oi[x['symbol'][:-4].lower()+'_idr']=v
                except: pass
    except Exception as e: print("ERR OI",e)
    try:
        j=requests.get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page=1&sparkline=false",timeout=10).json()
        for x in j:
            try: mcap[str(x.get('symbol','')).lower()+'_idr']=float(x.get('market_cap_change_percentage_24h',0) or 0)
            except: pass
    except Exception as e: print("ERR MCAP",e)
    return oi,mcap
```
```python
def scan():
    now=datetime.now(WIB).strftime("%H:%M:%S WIB"); now_ts=int(time.time())
    vol_hist=load_json(VOL_FILE); price_hist=load_json(PRICE_FILE); oi_hist=load_json(OI_FILE); global_hist=load_json(GLOBAL_FILE); prerun_hist=load_json(PRERUN_FILE); last_tier=load_json(LAST_TIER_FILE); fall_hist=load_json(FALL_FILE)
    new_vol={}; new_price={}; new_oi={}; new_global={}; new_prerun={}; new_last_tier={}; new_fall={}
    tickers=get_tickers(); gdata,gsrc,gprice,has_global,gex=get_global(); oi_data,mcap_data=get_oi_mcap()
    T={k:[] for k in ['gas','pumpcepet','global','indo','bahaya','koreksi','gap0','gap1b','telat','breakout','breakout_ext','grind','radar','radar_classic','oi','lead','watch','lanjutan','volglobal','trending','global_radar','merambat','explosive','muda','receh','vreversal','pre_run','konfirmasi','kapitulasi','discount','akum']}
    top_other=[]; USD_IDR=16500
    try:
        j=requests.get("https://indodax.com/api/tickers",timeout=10).json(); tk=j.get('tickers',{})
        if float(tk.get('usdt_idr',{}).get('last',0))>0: USD_IDR=float(tk['usdt_idr']['last'])
    except Exception as e: print("ERR USD_IDR",e)
    for k,v in gprice.items():
        gh=[e for e in global_hist.get(k,[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]; gh.append({"ts":now_ts,"price":float(v)}); new_global[k]=gh
    for t in tickers:
        sym=t['sym']; price=t['last']; low=t['low']; high=t['high']; naik=t['naik']; pos=t['pos']; vol=t['vol']
        prev_tier=last_tier.get(t['pair'],"") if isinstance(last_tier.get(t['pair']),str) else ""
        gkey=GLOBAL_ALIAS.get(t['pair'],t['pair']); gkey_use=gkey if gkey in gdata else t['pair']
        if gkey_use not in gdata and t['pair'].endswith('sol_idr') and t['pair'].replace('sol_idr','_idr') in gdata: gkey_use=t['pair'].replace('sol_idr','_idr')
        if gkey_use not in gdata and GLOBAL_ALIAS.get(t['pair']) in gdata: gkey_use=GLOBAL_ALIAS[t['pair']]
        if t['pair'] in NO_GLOBAL_TICKERS:
            has_g=False; gp=0; gp_txt="Global - [NO GLOBAL]"; g_chg_15m=0; g_chg_60m=0; premium=999; prem_txt="Prem - [NO GLOBAL]"
        else:
            gp=gdata.get(gkey_use,0); n_ex=gex.get(gkey_use,0); gname="1 EX DOANG" if n_ex<=1 else f"MEDIAN {n_ex}/10 EX"; gp_txt=f"Global {gp:.1f}% [{gname}]"; has_g=gkey_use in has_global
            ghist=[e for e in global_hist.get(gkey_use,[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600] or [e for e in global_hist.get(t['pair'],[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
            g15=get_closest(ghist,now_ts,900); g60=get_closest(ghist,now_ts,3600)
            cur_gprice=float(gprice.get(gkey_use,gprice.get(t['pair'],0)) or 0)
            g_chg_15m=((cur_gprice-g15["price"])/g15["price"]*100) if g15 and g15.get("price",0)>0 and cur_gprice>0 else 0
            g_chg_60m=((cur_gprice-g60["price"])/g60["price"]*100) if g60 and g60.get("price",0)>0 and cur_gprice>0 else 0
            if has_g and cur_gprice>0:
                fair=cur_gprice*USD_IDR; premium=(price-fair)/fair*100 if fair>0 else 999
                if premium>100 or premium<-50: premium=999; prem_txt="Prem ? [MAPPING?]"
                else: prem_txt=f"Prem {premium:.1f}%"
            else:
                premium=999; prem_txt="Prem - [NO GLOBAL]"
                if not has_g: gp_txt="Global - [NO GLOBAL]"
        prem_ok=premium<10; global_sehat=(not has_g) or gp>=-2; global_sehat_breakout=(not has_g) or (gp>=-2 and (gp>=0 or g_chg_15m>=0)); global_merah_dalam=has_g and gp<-2
        phist=[e for e in price_hist.get(t['pair'],[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        vhist=[e for e in vol_hist.get(t['pair'],[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        ohist=[e for e in oi_hist.get(t['pair'],[]) if isinstance(e,dict) and now_ts-e.get("ts",0)<7*3600]
        p5=get_closest(phist,now_ts,300); p15=get_closest(phist,now_ts,900); p30=get_closest(phist,now_ts,1800); p60=get_closest(phist,now_ts,3600); v5=get_closest(vhist,now_ts,300); v60=get_closest(vhist,now_ts,3600); o60=get_closest(ohist,now_ts,3600)
        def chg(p): return ((price-p["price"])/p["price"]*100) if p and p.get("price",0)>0 else 0
        chg_5m=chg(p5); chg_15m=chg(p15); chg_30m=chg(p30); chg_60m=chg(p60)
        vol_delta_1j=(vol-v60["vol"]) if v60 else 0; vol_share_1j=(vol_delta_1j/vol*100) if vol>0 and v60 else 0
        vol_delta_5m=max(0,vol-v5["vol"]) if v5 else 0; vol_avg_5m=max(0,vol_delta_1j)/12 if v60 else 0
        vol_surge_5m=bool(v5 and vol_delta_5m>=max(2_000_000,vol_avg_5m*1.8))
        cur_oi=oi_data.get(t['pair'],0) or oi_data.get(gkey_use,0); has_oi=cur_oi>0 and o60 and o60.get("oi",0)>0
        oi_1j_chg=((cur_oi-o60["oi"])/o60["oi"]*100) if has_oi else 0
        vhist.append({"ts":now_ts,"vol":vol}); new_vol[t['pair']]=vhist; phist.append({"ts":now_ts,"price":price}); new_price[t['pair']]=phist
        if cur_oi>0: ohist.append({"ts":now_ts,"oi":cur_oi}); new_oi[t['pair']]=ohist
        elif ohist: new_oi[t['pair']]=ohist
        ent_low=min(low*1.01,price*0.99); ent_high=min(low*1.03,price*0.995)
        if ent_high<=ent_low: ent_low=price*0.98; ent_high=price*0.99
        ent_txt=f"{fmt(ent_low)}-{fmt(ent_high)} OB"; cut=ent_low*0.97; tp1=ent_high*1.10; tp2=ent_high*1.25
        gap=(gp-naik) if has_g else 0; harga_low_ratio=price/low if low>0 else 1.0
        is_watch_pucuk=naik>=15 and pos>80 and chg_15m<5 and vol>=200_000_000
        is_vert_raw=(naik>=40 or (prev_tier in ("receh","explosive") and naik>=35 and pos>=60)) or (sym in TOKEN_SAHAM and naik>=15 and (pos>=85 or chg_15m>=5))
        fall_now=is_vert_raw and chg_15m<=-5 and pos<85
        prev_fall=int(fall_hist.get(t['pair'],0) or 0) if isinstance(fall_hist.get(t['pair']),int) else 0
        fall_count=prev_fall+1 if fall_now else 0; new_fall[t['pair']]=fall_count
        is_vert_fall=(fall_count>=2) or (fall_now and chg_30m<=-5 and chg_60m<0); is_vert_fall_1=fall_now and not is_vert_fall
        is_vert_lock=is_vert_raw and not is_vert_fall and not is_vert_fall_1
        if is_vert_fall_1: is_vert_lock=True
        global_datar=(not has_g) or gp<5.0; prem_meledak=premium>10 or premium==999
        is_explosive_raw=naik>=15.0 and (pos>=85 or chg_15m>=5.0) and vol>=15_000_000 and global_datar and prem_meledak and (naik>=40 or chg_15m>0)
        is_receh_noglob=(not is_vert_lock) and premium==999 and 20<=naik<=80 and pos>=50 and vol>=15_000_000 and global_datar
        is_receh_noglob_sticky=(not is_vert_lock) and premium==999 and prev_tier=="receh" and 18<=naik<=80 and pos>=45 and vol>=15_000_000 and global_datar
        is_receh_sticky=(prev_tier=="receh" and premium==999 and 15<=naik<=80 and pos>=45 and vol>=15_000_000 and chg_15m>=-2 and not is_vert_lock)
        is_gala_pattern=(not is_vert_lock) and premium==999 and 18<=naik<=30 and 60<=pos<=75 and 0<=chg_15m<=5 and vol>=200_000_000
        gala_tag=" [POLA GALA - SIAP TERBANG! Pos naik, +15m balik plus, Naik lewat 20%]" if is_gala_pattern else ""
        is_receh_explosive=(not is_vert_lock) and (is_explosive_raw and (vol<100_000_000 or price<100 or premium>50 or premium==999) or is_receh_noglob or is_receh_noglob_sticky or is_receh_sticky)
        is_receh_1candle=(not is_vert_lock) and (not has_g or premium==999) and 15_000_000<=vol<=150_000_000 and chg_15m>=15 and 10<=naik<=35 and pos>=70
        is_receh_sepi=(not is_vert_lock) and vol<50_000_000 and naik>=10 and pos>=85 and chg_15m>=8 and premium<20
        is_explosive=is_explosive_raw and not is_receh_explosive and vol>=100_000_000 and premium<=50 and price>=20
        is_muda=(not is_vert_lock) and 8<=naik<15 and (chg_5m>=2 or chg_15m>=5) and pos>=60 and vol>=15_000_000 and global_datar and premium>0 and vol_surge_5m and not is_explosive and not is_explosive_raw
        is_vreversal=(not is_vert_lock) and 8<=naik<=25 and chg_5m>=3 and chg_15m>=5 and 40<=pos<=70 and vol>=500_000_000 and vol_surge_5m and not is_explosive and not is_explosive_raw
        vol_label="TIPIS!" if vol<150_000_000 else ("GEDE!" if vol>=500_000_000 else "SEDANG!")
        is_tipis=(not is_vert_lock) and chg_15m>=8 and 10<=naik<=35 and pos>=85 and 50_000_000<=vol<=150_000_000 and premium<10 and (not has_g or gp<20) and not global_merah_dalam and (price/high>0.95 if high>0 else False) and not is_watch_pucuk and not is_explosive and not is_receh_explosive and not is_receh_1candle and not is_receh_sepi and not (premium==999 and naik>=20)
        is_pump1=(not is_vert_lock) and chg_15m>=8 and vol>=300_000_000 and pos>=60 and naik>=10 and (price/high>0.85 if high>0 else False) and not is_watch_pucuk and not is_explosive and not is_receh_explosive and not (premium==999 and naik>=20)
        is_bandar_pump=(not is_vert_lock) and naik>=15 and gp<5 and (premium>15 or premium<-20 or not has_g) and vol>=200_000_000 and 50<=pos<=80 and chg_15m>2 and not is_explosive and not is_receh_explosive and not (premium==999 and naik>=20) and not is_receh_noglob
        is_pump=is_pump1 or is_bandar_pump
        is_trending=(has_g and (gp>=10 or naik>=15) and vol>=100_000_000 and pos>=60) or ((not has_g) and naik>=20 and pos>=60 and vol>=200_000_000)
        is_breakout_blocked_global=(10<=naik<=50 and 40<=pos<=75 and vol>=1_000_000_000 and chg_15m>0.5 and has_g and not global_sehat_breakout)
        is_breakout_raw=(not is_vert_lock) and 10<=naik<=50 and 40<=pos<=75 and vol>=1_000_000_000 and chg_15m>0.5 and not (high>0 and price/high<0.85) and not is_watch_pucuk and not is_explosive and not is_receh_explosive and not is_breakout_blocked_global and global_sehat_breakout
        is_breakout_sticky=(prev_tier=="breakout" and 10<=naik<=50 and 40<=pos<=78 and vol>=1_000_000_000 and chg_15m>0 and not (high>0 and price/high<0.85) and not is_vert_lock and global_sehat_breakout)
        is_breakout=is_breakout_raw or is_breakout_sticky
        is_disc_global=(-20<=premium<=-5) and pos<=30 and naik<=5 and vol>=100_000_000 and chg_15m>=-1 and gp>-2 and not (high>0 and price/high<0.85) and not is_vert_lock and not is_explosive and not is_explosive_raw
        is_disc_low=(pos<=15) and 0<=naik<=5 and 0.3<=chg_15m<=1.5 and vol>=150_000_000 and gp>-2 and premium<10 and not (high>0 and price/high<0.85) and not is_vert_lock and not is_explosive and not is_explosive_raw
        is_discount=is_disc_global or is_disc_low
        is_merambat_asli=0.3<=chg_15m<=1.5 and 0.6<=chg_30m<=3 and 1<=chg_60m<=5 and vol_share_1j>=2 and 0<=naik<=15 and 5<=pos<=60 and vol>=80_000_000 and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not (high>0 and price/high<0.85) and global_sehat and not is_discount
        is_merambat_loose=0.2<=chg_15m<=1.5 and 0.4<=chg_30m<=3 and 0.8<=chg_60m<=5 and 0.8<=vol_share_1j<2 and 0<=naik<=15 and 5<=pos<=65 and vol>=50_000_000 and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not (high>0 and price/high<0.85) and global_sehat and not is_discount
        is_merambat_sticky=(prev_tier=="merambat" and chg_15m>=-0.5 and chg_60m>0 and 0<=naik<=15 and 5<=pos<=65 and vol>=50_000_000 and not is_watch_pucuk and not is_explosive and not is_explosive_raw and global_sehat and not is_discount)
        is_merambat=is_merambat_asli or is_merambat_loose or is_merambat_sticky
        is_radar_classic=3<=naik<=10 and 20<=pos<=50 and vol>=200_000_000 and 0.2<=chg_15m<=1 and chg_60m>1 and vol_share_1j>=3 and premium<8 and harga_low_ratio<1.07 and not (high>0 and price/high<0.85) and global_sehat and not is_explosive and not is_explosive_raw and not is_discount
        is_radar_cepet=3<=naik<=12 and 20<=pos<=60 and vol>=200_000_000 and 0.1<=chg_15m<=2 and chg_60m>1.5 and vol_share_1j>=3 and premium<10 and harga_low_ratio<1.10 and not (high>0 and price/high<0.85) and global_sehat and not is_explosive and not is_explosive_raw and not is_radar_classic and not is_discount
        pre_naik=0.3<=chg_5m<=2.5 and 0.5<=chg_15m<=4 and 0<=naik<=12 and 15<=pos<=75 and vol>=30_000_000 and vol_surge_5m and harga_low_ratio<1.12 and (price/high>0.90 if high>0 else False)
        pre_akum=0<=chg_5m<=0.3 and 0<=chg_15m<=0.5 and 0<=naik<=12 and 5<=pos<=75 and vol>=30_000_000 and vol_delta_5m>=max(2_000_000,vol_avg_5m*1.5) and vol_share_1j>=30 and harga_low_ratio<1.08 and (price/high>0.80 if high>0 else False)
        is_pre_run_sticky=(prev_tier=="pre_run" and chg_15m>0 and 0<=naik<=12 and 5<=pos<=75 and vol>=30_000_000 and global_sehat and not is_discount)
        is_akum=(not is_vert_lock) and -0.5<=chg_15m<=0.8 and -1<=chg_60m<=2 and 0<=naik<=6 and 10<=pos<=55 and vol>=80_000_000 and vol_share_1j>=10 and vol_delta_5m>=max(1_500_000,vol_avg_5m*1.5) and harga_low_ratio<1.10 and premium<10 and (price/high>0.85 if high>0 else False) and global_sehat and not is_discount
        is_akum_kuat=is_akum and vol_share_1j>=20 and vol>=200_000_000
        is_pre_run=(pre_naik or pre_akum or is_pre_run_sticky) and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_merambat and not is_radar_classic and not is_radar_cepet and global_sehat and not is_discount
        prev=prerun_hist.get(t['pair']) if isinstance(prerun_hist.get(t['pair']),dict) else None
        was=bool(prev and 0<now_ts-prev.get("ts",0)<=1800)
        is_konfirmasi=was and chg_5m>=0 and 0.5<=chg_15m<=4 and pos<=75 and naik<=15 and vol>=prev.get("vol",0) and price>=prev.get("price",0)*0.99 and not is_watch_pucuk and not is_explosive and not is_explosive_raw and global_sehat
        if is_pre_run: new_prerun[t['pair']]={"ts":now_ts,"price":price,"vol":vol}
        elif was: new_prerun[t['pair']]=prev
        is_kapitulasi_raw=has_g and -15<=gp<=-7 and pos<=25 and naik<=10 and vol>=250_000_000 and premium<5 and chg_15m>=0.5 and chg_5m>=0 and not is_explosive and not is_explosive_raw and not is_discount
        is_kapitulasi_sticky=(prev_tier=="kapitulasi" and has_g and -15<=gp<=-7 and pos<=25 and naik<=10 and vol>=250_000_000 and premium<5 and chg_15m>=-0.5 and chg_5m>=-0.5 and not is_explosive and not is_explosive_raw and not is_discount)
        is_kapitulasi=is_kapitulasi_raw or is_kapitulasi_sticky
        is_jaring=10<=naik<=40 and 40<=pos<=75 and vol>=15_000_000 and not is_explosive and not is_explosive_raw and not is_vert_lock
        gas_ok=True if (p15 is None or p60 is None) else (abs(chg_15m)<1.5 and abs(chg_60m)<2)
        is_gas_raw=(0<=naik<=4 and 5<=pos<=40 and gas_ok and vol>=50_000_000 and vol_share_1j>=1.5 and chg_15m>=-0.5 and chg_60m>0.1 and not (high>0 and price/high<0.85) and global_sehat and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount)
        is_gas_sticky=(prev_tier=="gas" and 0<=naik<=5 and 5<=pos<=45 and vol>=50_000_000 and -1<=chg_15m<=1.5 and chg_60m>0 and not (high>0 and price/high<0.85) and global_sehat and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount)
        is_gas=is_gas_raw or is_gas_sticky
        claimed=False; cur_tier=""
        def add(key,score,line,top_line=None,top_score=None):
            nonlocal claimed,cur_tier
            if claimed: return False
            claimed=True; cur_tier=key; T[key].append((score,line))
            if top_line: top_other.append((top_score if top_score is not None else score,top_line))
            return True
        if sym in WATCH_ONLY:
            if naik>=10 and vol>=100_000_000: T['trending'].append((naik,f"👀 WATCH ONLY TERBANG! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | CEK MANUAL! BOT TIDAK ENTRY! | MODAL 0!"))
            new_last_tier[t['pair']]="trending"; continue
        if is_vert_lock and vol>=15_000_000:
            rt_low=price*0.85; rt_high=price*0.90; tag="TOKEN SAHAM" if sym in TOKEN_SAHAM else "VERTIKAL"
            is_vert_receh=(vol<100_000_000 or price<=110 or premium>50 or premium==999 or (prev_tier=="receh" and price<=120))
            modal_txt="MODAL 50rb!"; tp1v=price*1.50; tp2v=price*2.0
            if not is_vert_receh: modal_txt="MODAL 100rb!"; tp1v=price*1.10; tp2v=price*1.25
            score_ex=naik+pos+chg_15m; fall_note=" | ⚠️ WATCH FALL 1/2! Kalau scan depan masih -5%, pindah ke FALL!" if is_vert_fall_1 else ""
            if is_vert_receh:
                line=f"🔥 EXPLOSIVE VERTIKAL RECEH! WATCH RETEST JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt} | SUDAH DI ATAS! PASANG LIMIT RETEST! | ENTRY {fmt(rt_low)}-{fmt(rt_high)} LIMIT RETEST! | CUT {fmt(rt_low*0.92)} | TP1 {fmt(tp1v)} TP2 {fmt(tp2v)} | {modal_txt}{fall_note}"
                add('receh',score_ex,line,f"🏆 TOP [VERTIKAL RECEH]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(rt_low)}-{fmt(rt_high)} LIMIT RETEST! JANGAN MARKET! | CUT {fmt(rt_low*0.92)} | TP1 {fmt(tp1v)} TP2 {fmt(tp2v)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {prem_txt} | {modal_txt}",score_ex+200)
            else:
                line=f"🔥 EXPLOSIVE {tag}! WATCH RETEST JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt} | SUDAH DI ATAS! PASANG LIMIT RETEST! | ENTRY {fmt(rt_low)}-{fmt(rt_high)} LIMIT RETEST! | CUT {fmt(rt_low*0.92)} | TP1 {fmt(tp1v)} TP2 {fmt(tp2v)} | {modal_txt}{fall_note}"
                add('explosive',score_ex,line,f"🏆 TOP [EXPLOSIVE {tag} RETEST]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(rt_low)}-{fmt(rt_high)} LIMIT RETEST! JANGAN MARKET! | CUT {fmt(rt_low*0.92)} | TP1 {fmt(tp1v)} TP2 {fmt(tp2v)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | {modal_txt}",score_ex+200)
        elif is_explosive:
            score_ex=naik+pos+chg_15m
            if naik<40 and sym not in TOKEN_SAHAM:
                line=f"🔥 EXPLOSIVE AWAL! BANDAR INDO NEMBAK! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt} | GLOBAL DATAR, INDO TERBANG SENDIRI! MARKET KECIL! CUT KETAT! | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.90)} | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | MODAL 100rb!"
                add('explosive',score_ex,line,f"🏆 TOP [EXPLOSIVE AWAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.90)} | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | MODAL 100rb!",score_ex+200)
                T['trending'].append((score_ex,line))
        is_bext=50<=naik<=200 and 40<=pos<=95 and vol>=500_000_000 and chg_15m>2 and -5<=premium<=5 and not (high>0 and price/high<0.85) and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_pump and not is_vert_lock and global_sehat_breakout
        if is_bext:
            add('breakout_ext',vol/1e9+naik,f"🚀 BREAKOUT EXT! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(price*0.85)} | TP1 {fmt(price*1.45)} TP2 {fmt(price*2)} | MODAL 200rb!",f"🏆 TOP [BREAKOUT EXT]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price*0.90)}-{fmt(price)} OB | CUT {fmt(price*0.85)} | TP1 {fmt(price*1.45)} TP2 {fmt(price*2)} | Naik {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",vol/1e9+naik)
        if is_muda:
            add('muda',chg_5m+chg_15m+vol/1e9,f"🟡 EXPLOSIVE MUDA! BANDAR BARU MASUK! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +5m {chg_5m:.1f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} Vol5m {vol_delta_5m/1e6:.1f}Mn | {gp_txt} | {prem_txt} | BELUM PUCUK! MARKET KECIL! CUT KETAT! | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.90)} | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | MODAL 100rb!",f"🏆 TOP [EXPLOSIVE MUDA]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.90)} | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | Indo {naik:.1f}% Pos {pos:.0f}% +5m {chg_5m:.1f}% +15m {chg_15m:.1f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | MODAL 100rb!",chg_5m+chg_15m+180)
        if is_receh_1candle:
            rt_low2=price*0.85; rt_high2=price*0.90; cut2=price*0.82
            add('receh',naik+chg_15m+50,f"🟠 RECEH 1 CANDLE! PUMP 1 CANDLE TIPIS! JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt} | POLA MRS! 1 CANDLE GEDE, VOL TIPIS! | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST 85-90%! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | MODAL 50rb SAJA! | RISIKO TINGGI!",f"🏆 TOP [RECEH 1 CANDLE]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {prem_txt} | MODAL 50rb!",naik+160)
        elif is_receh_sepi:
            rt_low2=price*0.85; rt_high2=price*0.90; cut2=price*0.82
            add('receh',naik+chg_15m+40,f"🟠 RECEH SEPI! VOL TIPIS, JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt} | POLA METIS! VOL <50Mn, ORDER BOOK KOSONG! | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST 85-90%! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | MODAL 50rb SAJA! | RISIKO TINGGI!",f"🏆 TOP [RECEH SEPI]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {prem_txt} | MODAL 50rb!",naik+155)
        elif is_receh_explosive:
            rt_low2=price*0.85; rt_high2=price*0.90; cut2=price*0.82
            lbl="RECEH STICKY" if is_receh_sticky and not is_receh_noglob else ("RECEH NOGLOBAL" if is_receh_noglob else "EXPLOSIVE RECEH MURNI")
            add('receh',naik+chg_15m,f"🟠 {lbl}! BANDAR INDO NEMBAK KOIN RECEH! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} | {gp_txt} | {prem_txt}{gala_tag} | JANGAN MARKET DI PUCUK! | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST 85-90%! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | MODAL 50rb SAJA! | RISIKO TINGGI!",f"🏆 TOP [{lbl}]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(rt_low2)}-{fmt(rt_high2)} LIMIT RETEST! | CUT {fmt(cut2)} | TP1 {fmt(price*1.50)} TP2 {fmt(price*2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {prem_txt} | MODAL 50rb!",naik+150)
        if is_vreversal:
            vcut=low*0.99
            add('vreversal',chg_15m+chg_5m+vol/1e9,f"🟣 V-REVERSAL! BARU BALIK DARI LOW! | {disp(sym)} Rp{fmt(price)} | Dari Low Naik {naik:.1f}% Pos {pos:.0f}% +5m {chg_5m:.1f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn {vol_label} Vol5m {vol_delta_5m/1e6:.1f}Mn | {gp_txt} | {prem_txt} | LOW V {fmt(low)}! | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(vcut)} DI BAWAH LOW V! | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | MODAL 100rb!",f"🏆 TOP [V-REVERSAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(vcut)} | TP1 {fmt(price*1.25)} TP2 {fmt(price*1.50)} | Dari Low {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Vol {vol/1e6:.0f}Mn | MODAL 100rb!",chg_15m+190)
        if is_discount:
            tipe="DISCOUNT GLOBAL" if is_disc_global else "DISCOUNT LOW"; dcut=price*0.95 if is_disc_global else low*0.99
            add('discount',abs(premium)+chg_15m+vol/1e9,f"🟢 {tipe}! POLA TEMEN 100%+! BELI BARANG MURAH! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +5m {chg_5m:.1f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | MASIH DI BAWAH! JANGAN KEJAR, BELI DI OB! | ENTRY {ent_txt} | CUT {fmt(dcut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | TP JAUH {fmt(price*2)} KALAU JADI VERTIKAL! | MODAL 200rb!",f"🏆 TOP [{tipe}]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(dcut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | TP JAUH {fmt(price*2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {prem_txt} | MODAL 200rb!",abs(premium)+chg_15m+100)
        if is_kapitulasi:
            kcut=price*0.96
            add('kapitulasi',chg_15m+vol/1e9,f"🟢 PANTUL KAPITULASI [WATCH PANTUL]! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +5m {chg_5m:.2f}% +15m {chg_15m:.2f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | GLOBAL JATUH, HARGA MULAI BERBALIK! TUNGGU +15m HIJAU 2 SCAN! | ENTRY {ent_txt} LIMIT! JANGAN MARKET! | CUT {fmt(kcut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 100rb!",f"🏆 TOP [PANTUL KAPITULASI]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} LIMIT! JANGAN MARKET! | CUT {fmt(kcut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 100rb!",chg_15m+30)
        if is_konfirmasi:
            add('konfirmasi',chg_15m+vol_share_1j,f"🟢 PRE-RUN KONFIRMASI! | {disp(sym)} Rp{fmt(price)} | +5m {chg_5m:.2f}% +15m {chg_15m:.2f}% +30m {chg_30m:.2f}% +1J {chg_60m:.2f}% Naik {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.96)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 100rb!",f"🏆 TOP [PRE-RUN KONFIRMASI]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.96)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | +15m {chg_15m:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 100rb!",chg_15m+120)
        if is_akum:
            akum_label="AKUM BANDAR DIEM KUAT" if is_akum_kuat else "AKUM BANDAR DIEM"
            add('akum',vol_share_1j+vol_delta_5m/1e6,f"🟣 {akum_label} [STAGE -2]! | {disp(sym)} Rp{fmt(price)} | HARGA DIEM! +5m {chg_5m:.2f}% +15m {chg_15m:.2f}% +1J {chg_60m:.2f}% Naik {naik:.1f}% Pos {pos:.0f}% | Vol 5m {vol_delta_5m/1e6:.1f}Mn Vol 1J {vol_share_1j:.1f}% Total {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | BANDAR LAGI NGUMPULIN DIEM-DIEM! BELUM NAIK! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [{akum_label}]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | +15m {chg_15m:.1f}% Vol 1J {vol_share_1j:.1f}% Vol {vol/1e6:.0f}Mn | MODAL 200rb!",vol_share_1j+100)
        if is_pre_run and not is_konfirmasi:
            label="PRE-RUN NAIK" if pre_naik else "PRE-RUN AKUMULASI DIEM"
            add('pre_run',vol_delta_5m/1e6+chg_5m*10,f"🟢 {label} [STAGE -1]! | {disp(sym)} Rp{fmt(price)} | +5m {chg_5m:.2f}% +15m {chg_15m:.2f}% +30m {chg_30m:.2f}% +1J {chg_60m:.2f}% Naik {naik:.1f}% Pos {pos:.0f}% | Vol 5m {vol_delta_5m/1e6:.1f}Mn Total {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | TUNGGU KONFIRMASI! | ENTRY {ent_txt} | CUT {fmt(cut)} | MODAL 200rb!")
        if is_merambat:
            mc=min(price*0.97,ent_low*0.97); label="MERAMBAT" if is_merambat_asli else "MERAMBAT LOOSE"
            add('merambat',vol_share_1j+chg_60m,f"🐢 {label} [STAGE 0]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +30m {chg_30m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(mc)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [MERAMBAT]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(mc)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | MODAL 200rb!",vol_share_1j+chg_60m+50)
        if is_gas:
            add('gas',vol_share_1j,f"⛽ GAS AWAL! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!",f"🏆 TOP [GAS AWAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!",vol_share_1j)
        if is_radar_classic:
            add('radar_classic',vol_share_1j+chg_60m,f"📡 RADAR CLASSIC! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.97)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [RADAR CLASSIC]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.97)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",vol_share_1j+chg_60m+80)
        if is_radar_cepet:
            add('radar',vol_share_1j+chg_60m,f"📡 RADAR CEPET! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.97)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [RADAR CEPET]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.97)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",vol_share_1j+chg_60m)
        if has_g and g_chg_15m>=1.5 and 0<=naik<=10 and pos<=70 and premium<20 and vol>=80_000_000 and (price/high>0.85 if high>0 else False) and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_vert_lock:
            add('global_radar',g_chg_15m+gp,f"🌍 GLOBAL RADAR RUNNING! | {disp(sym)} Rp{fmt(price)} | Global +15m {g_chg_15m:.1f}% 24J {gp:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [GLOBAL RADAR]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} MARKET! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Global +15m {g_chg_15m:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",g_chg_15m+gp+100)
        lead_ok=chg_15m>=-3 and chg_60m>=-3
        is_lead_a=has_g and gp>=12 and gap>5 and 0<=naik<=6 and pos<=50 and prem_ok and vol>=20_000_000 and not (high>0 and price/high<0.85) and lead_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat
        is_lead_b=has_g and gp>=5 and gap>=1.5 and 0<=naik<=6 and pos<=50 and prem_ok and vol>=20_000_000 and not (high>0 and price/high<0.85) and lead_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat
        is_lead_bagus=has_g and 4<=gp<=8 and 2<=gap<=4.5 and 1.5<=naik<=3.5 and 25<=pos<=45 and vol>=20_000_000 and not (high>0 and price/high<0.85) and lead_ok and prem_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat
        if is_lead_a or is_lead_b:
            label="A-KUAT" if is_lead_a else "B-PRIORITY"
            if is_lead_bagus: label="BAGUS - AZTEC PATTERN"
            score=gp+gap-(0 if is_lead_bagus else 100); etxt=f"{fmt(price)} LIMIT!" if vol<50_000_000 else f"{fmt(price)} MARKET!"
            add('lead',score,f"🌍 GLOBAL LEAD [{label}]! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% GAP {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {etxt} | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [GLOBAL LEAD]! | {disp(sym)} Rp{fmt(price)} | ENTRY {etxt} | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Global {gp:.1f}% GAP {gap:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",score)
        if has_g and gap>2 and vol>=100_000_000 and naik<5 and pos<60 and not (high>0 and price/high<0.85) and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat:
            add('gap0',gap,f"💥 TIER 0 GAP! | {disp(sym)} Rp{fmt(price)} | GAP {gap:.1f}% | ENTRY {fmt(ent_low)}-{fmt(ent_high)} OB | Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!")
        if has_g and gap>2 and gp>=3 and 2<=naik<=8 and vol>=150_000_000 and prem_ok and not (high>0 and price/high<0.85) and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat:
            add('gap1b',gap,f"🚀 TIER 1B GAP! | {disp(sym)} Rp{fmt(price)} | GAP {gap:.1f}% | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!")
        if is_breakout:
            score=vol/1e9+naik; sticky_note=" [STICKY - Kemarin BREAKOUT, +15m lagi dingin dikit]" if is_breakout_sticky and not is_breakout_raw else ""
            add('breakout',score,f"🚀 BREAKOUT RETEST!{sticky_note} | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.95)}-{fmt(price)} OB RETEST! JANGAN MARKET! | CUT {fmt(price*0.92)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [BREAKOUT]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price*0.95)}-{fmt(price)} OB RETEST! JANGAN MARKET! | CUT {fmt(price*0.92)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!",score)
        anti=chg_15m>0.5 and chg_60m>-2 and (price/high>0.80 if high>0 else False); base=0<=naik<=30 and pos<=70 and vol>=500_000_000 and premium<15
        if has_oi and oi_1j_chg>3 and anti and base and not (high>0 and price/high<0.85) and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat:
            score=oi_1j_chg+(gp if has_g else 0)+naik
            add('oi',score,f"🔥 OI REAL! | {disp(sym)} Rp{fmt(price)} | OI +{oi_1j_chg:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% | {prem_txt} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [OI REAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} OI REAL! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | OI +{oi_1j_chg:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",score)
        if (not has_oi) and vol_share_1j>=5 and has_g and gp>=2 and anti and base and not (high>0 and price/high<0.85) and not is_explosive and not is_explosive_raw and not is_vert_lock and global_sehat:
            score=vol_share_1j+gp+naik
            add('volglobal',score,f"🔥 VOL+GLOBAL! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}% Global {gp:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!",f"🏆 TOP [VOL+GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {fmt(price)} VOL+GLOBAL! | CUT {fmt(price*0.95)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | Vol 1J {vol_share_1j:.1f}% Global {gp:.1f}% Naik {naik:.1f}% Pos {pos:.0f}% | MODAL 200rb!",score)
        indo_a=vol>=150_000_000 and 0<=naik<=3 and 15<=pos<=45 and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount and global_sehat
        indo_b=vol>=300_000_000 and 0<=naik<=5 and 10<=pos<=50 and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount and global_sehat
        if (indo_a or indo_b) and not (high>0 and price/high<0.85) and not global_merah_dalam:
            tipe="A-MELEDAK" if indo_a else "B-GEDE"
            add('indo',vol_share_1j,f"👑 BANDAR INDO [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!",f"🏆 TOP [BANDAR INDO]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!",vol_share_1j)
        ga=has_g and gp>=3 and 0.3<=naik<=5 and pos<=45 and vol>=150_000_000 and prem_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount and global_sehat
        gb=has_g and gp>=5 and 0<=naik<=5 and pos<=45 and vol>=80_000_000 and prem_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount and global_sehat
        gc=has_g and gp>=2 and 0<=naik<=3 and pos<=30 and vol>=200_000_000 and prem_ok and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount and global_sehat
        if (ga or gb or gc) and not (high>0 and price/high<0.85) and global_sehat:
            tipe="A-GLOBAL" if ga else ("B-GLOBAL" if gb else "C-GLOBAL"); score=gp+vol_share_1j
            add('global',score,f"🌍 BULLISH GLOBAL [{tipe}]! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!",f"🏆 TOP [BULLISH GLOBAL]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Indo {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!",score)
        if 0<=naik<=5 and 5<=pos<=45 and vol>=150_000_000 and vol_share_1j>=3 and not (high>0 and price/high<0.85) and global_sehat and not is_explosive and not is_explosive_raw and not is_vert_lock and not is_discount:
            add('pumpcepet',vol_share_1j,f"🚀 PUMP CEPET! | {disp(sym)} Rp{fmt(price)} | Vol 1J {vol_share_1j:.1f}% | Naik {naik:.1f}% Pos {pos:.0f}% +1J {chg_60m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | MODAL 200rb!",f"🏆 TOP [PUMP CEPET]! | {disp(sym)} Rp{fmt(price)} | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} TP2 {fmt(tp2)} | Naik {naik:.1f}% Pos {pos:.0f}% Vol {vol/1e6:.0f}Mn | {gp_txt} | MODAL 200rb!",vol_share_1j)
        if not claimed:
            if is_tipis:
                T['trending'].append((9998,f"🔥 PUMP TIPIS AWAL! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.93)} | TP1 {fmt(price*1.15)} TP2 {fmt(price*1.30)} | MODAL 100rb!")); claimed=True; cur_tier="trending"
            elif is_vert_fall:
                T['trending'].append((naik,f"👀 WATCH PUCUK - VERTIKAL FALL! JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | VERTIKAL SUDAH JATUH 2 SCAN! TUNGGU STABIL! | ENTRY {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 100rb!")); claimed=True; cur_tier="trending"
            elif is_breakout_blocked_global:
                T['trending'].append((naik,f"🔥 WATCH TRENDING - BREAKOUT DITOLAK GLOBAL! JANGAN KEJAR! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | GLOBAL MERAH, BREAKOUT PALSU! | TUNGGU RETEST {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 200rb!")); claimed=True; cur_tier="trending"
            elif is_watch_pucuk and not is_pump:
                T['trending'].append((naik,f"👀 WATCH PUCUK! JANGAN MARKET! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | ENTRY {fmt(price*0.90)} | CUT {fmt(price*0.85)} | MODAL 100rb!")); claimed=True; cur_tier="trending"
            elif is_pump:
                label="PUMP 1 CANDLE" if is_pump1 else "BANDAR INDO PUMP"
                T['trending'].append((9999,f"🔥 {label}! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | Global {gp:.1f}% {prem_txt} | ENTRY {fmt(price)} MARKET KECIL! | CUT {fmt(price*0.97)} | TP1 {fmt(price*1.08)} TP2 {fmt(price*1.15)} | MODAL 100rb!")); claimed=True; cur_tier="trending"
            elif is_trending and not is_breakout:
                T['trending'].append((gp+naik,f"🔥 WATCH TRENDING! JANGAN KEJAR! | {disp(sym)} Rp{fmt(price)} | Global {gp:.1f}% Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {prem_txt} | TUNGGU RETEST {fmt(price*0.85)}-{fmt(price*0.90)} | CUT {fmt(price*0.82)} | MODAL 200rb!")); claimed=True; cur_tier="trending"
            elif naik>=20 and pos>=60 and vol>=200_000_000 and not (high>0 and price/high<0.85) and not is_breakout:
                T['trending'].append((naik,f"🔥 WATCH NAIK TERUS [CATCH-ALL]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.85)}-{fmt(price*0.90)} OB | CUT {fmt(price*0.82)} | TP {fmt(price*1.10)} | MODAL 100rb!")); claimed=True; cur_tier="trending"
            elif is_jaring:
                T['lanjutan'].append(f"👀 WATCH PUMP LANJUTAN [JARING - BIAR TIDAK HILANG]! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.90)}-{fmt(price*0.95)} OB | CUT {fmt(price*0.85)} | TP {fmt(price*1.10)} | MODAL 100rb!"); claimed=True; cur_tier="lanjutan"
            else:
                is_dead=high>0 and price/high<0.85; is_jeblok=global_merah_dalam; is_radar=is_radar_classic or is_radar_cepet
                if 5<=naik<=25 and 30<=pos<=80 and vol>=200_000_000 and chg_15m>0 and chg_60m>1.5 and vol_share_1j>=3 and not is_dead and not is_jeblok and not is_pump and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_radar and not is_vert_lock:
                    T['telat'].append(f"⚠️ WATCH TELAT! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.90)}-{fmt(price*0.95)} OB | CUT {fmt(price*0.85)} | TP {fmt(price*1.10)} | MODAL 100rb!"); claimed=True; cur_tier="telat"
                is_grind=10<=naik<=60 and 75<=pos<=85 and vol>=500_000_000 and chg_15m>0 and chg_60m>0 and not is_dead and not is_pump and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_vert_lock
                if is_grind:
                    T['grind'].append((vol/1e9+naik,f"🌊 TREND GRIND! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.92)}-{fmt(price*0.95)} OB | CUT {fmt(price*0.90)} | TP1 {fmt(price*1.10)} TP2 {fmt(price*1.25)} | MODAL 200rb!")); claimed=True; cur_tier="grind"
                mom_kuat=chg_15m>2 and vol>=500_000_000; calon=(pos>80 and naik>15) or (chg_15m<-3 and pos>70); calon_mahal=has_g and 30<premium<100 and naik>10 and pos>20
                is_koreksi=(calon or calon_mahal) and not is_bext and not mom_kuat and not is_grind and not is_radar and -3<=chg_15m<=2 and vol>=200_000_000 and not is_pump and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_vert_lock
                if is_koreksi:
                    T['koreksi'].append(f"⚠️ WATCH KOREKSI! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price*0.90)} | CUT {fmt(price*0.85)} | TP {fmt(price*1.20)} | MODAL 200rb!"); claimed=True; cur_tier="koreksi"
                mom_hidup=chg_15m>5 and premium<10
                bahaya=calon and not mom_hidup and not is_tipis and not is_bext and not mom_kuat and not is_koreksi and not is_grind and not is_radar and not is_pump and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_trending and not is_vert_lock
                bahaya_mahal=calon_mahal and not mom_hidup and not is_tipis and not is_bext and not mom_kuat and not is_koreksi and not is_grind and not is_radar and not is_pump and not is_watch_pucuk and not is_explosive and not is_explosive_raw and not is_trending and not is_vert_lock
                if bahaya or bahaya_mahal:
                    if bahaya_mahal and not bahaya: T['bahaya'].append(f"⛔ PUMP BAHAYA - MAHAL! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL {premium:.0f}%! JANGAN BELI!")
                    else: T['bahaya'].append(f"⛔ PUMP BAHAYA - PUCUK! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | JANGAN KEJAR!")
                    claimed=True; cur_tier="bahaya"
                if has_g and 30<premium<100 and 0<=naik<=10 and pos<20 and chg_15m>=-2 and vol>=30_000_000 and not is_explosive and not is_explosive_raw and not is_vert_lock:
                    T['watch'].append(f"👀 WATCH INDO LEAD! | {disp(sym)} Rp{fmt(price)} | Indo {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | INDO MAHAL! | ENTRY {ent_txt} | CUT {fmt(cut)} | TP1 {fmt(tp1)} | MODAL 200rb!"); claimed=True; cur_tier="watch"
                if 30<=naik<=60 and 40<=pos<=70 and 20_000_000<=vol<=200_000_000 and (premium<-20 or premium>30) and -3<=chg_15m<=1 and not is_explosive and not is_explosive_raw and not is_vert_lock:
                    T['lanjutan'].append(f"👀 WATCH PUMP LANJUTAN! | {disp(sym)} Rp{fmt(price)} | Naik {naik:.1f}% Pos {pos:.0f}% +15m {chg_15m:.1f}% | Vol {vol/1e6:.0f}Mn | {gp_txt} | {prem_txt} | ENTRY {fmt(price)} | CUT {fmt(price*0.93)} | TP1 {fmt(price*1.15)} | MODAL 200rb!"); claimed=True; cur_tier="lanjutan"
        if cur_tier: new_last_tier[t['pair']]=cur_tier
        elif prev_tier: new_last_tier[t['pair']]=prev_tier
    save_json(VOL_FILE,new_vol); save_json(PRICE_FILE,new_price); save_json(OI_FILE,new_oi); save_json(GLOBAL_FILE,new_global); save_json(PRERUN_FILE,new_prerun); save_json(LAST_TIER_FILE,new_last_tier); save_json(FALL_FILE,new_fall)
    def srt(lst): return [x[1] for x in sorted(lst,key=lambda y:y[0],reverse=True)] if lst and isinstance(lst[0],tuple) else lst
    S={k:srt(v) for k,v in T.items()}
    top5=[]; seen=set()
    for score,line in sorted(top_other,key=lambda x:x[0],reverse=True):
        try: sp=line.split("|")[1].strip().split(" ")[0]
        except: sp=line
        if sp not in seen: seen.add(sp); top5.append(line)
        if len(top5)>=5: break
    warn=" ⚠️ KOINS TURUN! CEK API!" if len(tickers)<120 else ""
    msg=f"=== V51.7 - NEO DIBUKA + POLA GALA + AKUM! {now} - {len(tickers)} KOINS{warn} ===\n"
    msg+=f"🏆 TOP 5 - Harga scan {now}! Cek App!:\n"+("\n".join(top5) if top5 else "Belum ada TOP 5!")+"\n\n"
    for title,key,empty in [("🔥 EXPLOSIVE INDO [MAX 5 - AWAL MARKET KECIL, VERTIKAL RETEST]","explosive","Belum ada EXPLOSIVE INDO!"),("🟡 EXPLOSIVE MUDA [MAX 5 - TANGKAP SEBELUM AWAL]","muda","Belum ada EXPLOSIVE MUDA!"),("🟠 EXPLOSIVE RECEH [MAX 5 - VERTIKAL RECEH + RECEH MURNI + 1 CANDLE + SEPI + NOGLOBAL + STICKY, MODAL 50RB!]","receh","Belum ada EXPLOSIVE RECEH!"),("🟣 V-REVERSAL [MAX 5 - BARU BALIK DARI LOW!]","vreversal","Belum ada V-REVERSAL!"),("🟢 DISCOUNT [MAX 5 - POLA TEMEN 100%+! BELI BARANG MURAH!]","discount","Belum ada DISCOUNT!"),("🟢 PANTUL KAPITULASI [MAX 5 - WATCH PANTUL, LIMIT OB]","kapitulasi","Belum ada PANTUL KAPITULASI!"),("🟣 AKUM BANDAR DIEM [MAX 5 - STAGE -2, BELUM NAIK, BANDAR NGUMPULIN]","akum","Belum ada AKUM BANDAR DIEM!"),("🟢 PRE-RUN KONFIRMASI [MAX 5]","konfirmasi","Belum ada PRE-RUN KONFIRMASI!"),("🟢 PRE-RUN RADAR [MAX 5]","pre_run","Belum ada PRE-RUN!"),("🐢 MERAMBAT [MAX 5]","merambat","Gak ada MERAMBAT!"),("🌍 GLOBAL RADAR RUNNING [MAX 5]","global_radar","Gak ada GLOBAL RADAR!"),("🌍 GLOBAL LEAD [MAX 5]","lead","Gak ada GLOBAL LEAD!"),("🔥 PUMP + TRENDING [MAX 5]","trending","Gak ada TRENDING!"),("📡 RADAR CLASSIC [MAX 5]","radar_classic","Belum ada RADAR CLASSIC!"),("📡 RADAR CEPET [MAX 5]","radar","Belum ada RADAR CEPET!"),("⚠️ WATCH TELAT [MAX 5]","telat","Gak ada TELAT!"),("🌊 TREND GRIND [MAX 5]","grind","Belum ada TREND GRIND!"),("⚠️ WATCH KOREKSI [MAX 5]","koreksi","Gak ada WATCH KOREKSI!"),("👀 WATCH INDO LEAD [MAX 5]","watch","Gak ada WATCH!"),("👀 WATCH PUMP LANJUTAN [MAX 10 - JARING BIAR TIDAK HILANG]","lanjutan","Gak ada PUMP LANJUTAN!"),("⛽ GAS AWAL [MAX 5]","gas","Belum ada GAS AWAL!"),("🚀 PUMP CEPET [MAX 5]","pumpcepet","Belum ada PUMP CEPET!"),("🌍 BULLISH GLOBAL [MAX 5]","global","Belum ada BULLISH GLOBAL!"),("👑 BANDAR INDO [MAX 5]","indo","Belum ada BANDAR INDO!"),("💥 GAP 0 [MAX 5]","gap0","Belum ada GAP!"),("🚀 GAP 1B [MAX 5]","gap1b","Tidak ada"),("🚀 BREAKOUT [MAX 5]","breakout","Belum ada BREAKOUT!"),("🚀 BREAKOUT EXT [MAX 5]","breakout_ext","Belum ada BREAKOUT EXT!"),("🔥 OI REAL [MAX 5]","oi","Belum ada OI REAL!"),("🔥 VOL+GLOBAL [MAX 5]","volglobal","Belum ada VOL+GLOBAL!"),("⛔ PUMP BAHAYA [MAX 5]","bahaya","Gak ada pump bahaya!")]:
        lim=10 if key=="lanjutan" else 5
        msg+=f"{title}:\n"+("\n".join(S[key][:lim]) if S[key] else empty)+"\n\n"
    msg+=f"📌 V51.7! Harga scan {now}! Cek App! Cron 5 menit!\n"
    return msg
def should_send(msg):
    markers=("🔥 EXPLOSIVE AWAL!","🔥 EXPLOSIVE VERTIKAL!","🔥 EXPLOSIVE TOKEN SAHAM!","🟡 EXPLOSIVE MUDA!","🟠 EXPLOSIVE RECEH!","🟠 RECEH 1 CANDLE!","🟠 RECEH SEPI!","🟠 RECEH NOGLOBAL!","🟠 RECEH STICKY!","🔥 EXPLOSIVE VERTIKAL RECEH!","🟣 V-REVERSAL!","🟢 DISCOUNT GLOBAL!","🟢 DISCOUNT LOW!","🟢 PANTUL KAPITULASI [","🟣 AKUM BANDAR DIEM","🟢 PRE-RUN KONFIRMASI! |","🔥 PUMP TIPIS AWAL! |","🔥 PUMP 1 CANDLE! |","🔥 BANDAR INDO PUMP! |","🌍 GLOBAL RADAR RUNNING! |","🐢 MERAMBAT [","🐢 MERAMBAT LOOSE [","📡 RADAR CLASSIC! |","📡 RADAR CEPET! |","⛽ GAS AWAL! |","👀 WATCH ONLY TERBANG! |")
    if any(l.startswith(markers) and " | " in l for l in msg.splitlines()): return True
    try: last=json.load(open(LAST_SEND_FILE)).get("ts",0)
    except: last=0
    return int(time.time())-last>=300
def mark_sent():
    try: json.dump({"ts":int(time.time())},open(LAST_SEND_FILE,"w"))
    except Exception as e: print("ERR MARK",e)
if __name__=="__main__":
    m=scan()
    if should_send(m):
        if send_tele(m): mark_sent()
    else: print("SKIP TELE - Anti-Spam!"); print(m)
```
