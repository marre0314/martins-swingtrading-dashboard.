"""Standalone index regime analysis; leaves existing signals and files untouched."""
import json, math
from pathlib import Path
import pandas as pd
import yfinance as yf

TRADES=json.loads(Path('backtest.json').read_text(encoding='utf-8'))['trades']
INDEX={'SE':'^OMX','US':'^GSPC'}
series={}
for market,ticker in INDEX.items():
    frame=yf.download(ticker,period='5y',interval='1d',auto_adjust=True,progress=False,threads=False)
    if frame.empty:raise RuntimeError(f'No index data for {ticker}; refusing to fabricate results')
    close=frame['Close'];close=close.iloc[:,0] if isinstance(close,pd.DataFrame) else close
    close=close.dropna(); e50=close.ewm(span=50,adjust=False,min_periods=200).mean();e200=close.ewm(span=200,adjust=False,min_periods=200).mean()
    series[market]=pd.DataFrame({'close':close,'ema50':e50,'ema200':e200}).dropna()

# Compare market regime on signal day; index last available close on/before signal date.
def eligible(t,variant):
    if variant=='none':return True
    df=series[t['market']];pos=df.index.searchsorted(pd.Timestamp(t['signal_date']),side='right')-1
    if pos<0:return False
    r=df.iloc[pos]
    return bool(r['close']>r['ema200'] and (variant=='ema200' or r['ema50']>r['ema200']))

def simulate(mode,variant,initial=20000,limit=4):
    entries=sorted((t for t in TRADES if t['strategy']==mode),key=lambda t:(t['entry_date'],(t['entry_price']-t['stop_price'])/t['entry_price'] if t['entry_price']>t['stop_price']>0 else float('inf'),t['symbol']))
    cash=float(initial);active=[];done=[];filtered=0;skipped=0
    for t in entries:
        remaining=[]
        for a in active:
            if a['exit_date']<t['entry_date']:cash+=a['value']+a['pnl'];done.append(a)
            else:remaining.append(a)
        active=remaining
        if not eligible(t,variant):filtered+=1;continue
        if len(active)>=limit or any(a['symbol']==t['symbol'] for a in active):skipped+=1;continue
        fx=10 if t['market']=='US' else 1;price=float(t['entry_price']);stop=float(t['stop_price'])
        if not price>stop>0:skipped+=1;continue
        equity=cash+sum(a['value'] for a in active)
        qty=math.floor(min(cash/(price*fx),.005*equity/((price-stop)*fx)))
        if qty<1:skipped+=1;continue
        value=qty*price*fx;cash-=value;active.append(dict(t,value=value,pnl=value*float(t['return_pct'])/100))
    for a in active:cash+=a['value']+a['pnl'];done.append(a)
    return {'end_sek':round(cash,2),'return_pct':round((cash/initial-1)*100,2),'trades':len(done),'wins':sum(a['pnl']>0 for a in done),'filtered_signals':filtered,'other_skipped':skipped}

out={'indices':INDEX,'notes':'Exploratory in-sample test. Fixed USD/SEK 10, no daily MTM, index close on signal date; missing EMA history excludes signals. No live signal changes.','results':{}}
for variant in ('none','ema200','ema50_ema200'):
    out['results'][variant]={mode:simulate(mode,variant) for mode in ('A','B')}
Path('market_filter.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out['results'],ensure_ascii=False,indent=2))
