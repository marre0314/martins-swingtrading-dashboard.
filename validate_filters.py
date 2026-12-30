"""Chronological holdout and daily close-to-close portfolio analysis. No live signal changes."""
import json,math
from pathlib import Path
import pandas as pd
import yfinance as yf

trades=json.loads(Path('backtest.json').read_text(encoding='utf-8'))['trades']
rows=json.loads(Path('data.json').read_text(encoding='utf-8'))['rows']
prices={};all_dates=set()
for r in rows:
    try: p=float(r['close'])
    except (KeyError,ValueError,TypeError):continue
    if not math.isfinite(p) or p<=0:continue
    prices.setdefault(r['symbol'],{})[r['date']]=p;all_dates.add(r['date'])
index={}
for market,sym in {'SE':'^OMX','US':'^GSPC'}.items():
    d=yf.download(sym,period='5y',interval='1d',auto_adjust=True,progress=False,threads=False)
    if d.empty:raise RuntimeError('No index data for '+sym)
    c=d['Close'];c=c.iloc[:,0] if isinstance(c,pd.DataFrame) else c
    c=c.dropna();index[market]=pd.DataFrame({'close':c,'ema50':c.ewm(span=50,adjust=False,min_periods=200).mean(),'ema200':c.ewm(span=200,adjust=False,min_periods=200).mean()}).dropna()

signal_dates=sorted(set(t['signal_date'] for t in trades));cut=signal_dates[int(len(signal_dates)*.7)]
# Avoid a position straddling the split by requiring entry and exit within the same segment.
def allowed(t,rule):
    if rule=='none':return True
    d=index[t['market']];i=d.index.searchsorted(pd.Timestamp(t['signal_date']),side='right')-1
    if i<0:return False
    v=d.iloc[i];return bool(v['close']>v['ema200'] and (rule=='ema200' or v['ema50']>v['ema200']))

def simulate(mode,rule,part):
    ts=[t for t in trades if t['strategy']==mode and (t['exit_date']<cut if part=='development' else t['entry_date']>=cut)]
    ts.sort(key=lambda t:(t['entry_date'],(t['entry_price']-t['stop_price'])/t['entry_price'] if t['entry_price']>t['stop_price']>0 else float('inf'),t['symbol']))
    cash=20000.;active=[];done=[];filtered=skipped=0
    for t in ts:
        remain=[]
        for a in active:
            if a['exit_date']<t['entry_date']:cash+=a['value']+a['pnl'];done.append(a)
            else:remain.append(a)
        active=remain
        if not allowed(t,rule):filtered+=1;continue
        if len(active)>=4 or any(a['symbol']==t['symbol'] for a in active):skipped+=1;continue
        fx=10 if t['market']=='US' else 1;p=float(t['entry_price']);stop=float(t['stop_price'])
        if not p>stop>0:skipped+=1;continue
        qty=math.floor(min(cash/(p*fx),.005*(cash+sum(a['value'] for a in active))/((p-stop)*fx)))
        if qty<1:skipped+=1;continue
        value=qty*p*fx;cash-=value;active.append(dict(t,value=value,pnl=value*float(t['return_pct'])/100,qty=qty))
    for a in active:cash+=a['value']+a['pnl'];done.append(a)
    if not done:return {'trades':0,'return_pct':0,'max_daily_drawdown_pct':None}
    starts={};ends={}
    for a in done:starts.setdefault(a['entry_date'],[]).append(a);ends.setdefault(a['exit_date'],[]).append(a)
    ds=sorted(d for d in all_dates if min(starts)<=d<=max(ends))
    balance=20000.;positions={};peak=balance;drawdown=0;util=[];missing=0
    for day in ds:
        for a in starts.get(day,[]):balance-=a['value'];positions[id(a)]=a
        for a in ends.get(day,[]):
            if id(a) in positions:balance+=a['value']+a['pnl'];del positions[id(a)]
        invested=0
        for a in positions.values():
            px=prices.get(a['symbol'],{}).get(day)
            if px is None:invested+=a['value'];missing+=1
            else:invested+=a['qty']*px*(10 if a['market']=='US' else 1)
        equity=balance+invested;peak=max(peak,equity);drawdown=min(drawdown,100*(equity/peak-1));util.append(invested/max(equity,1))
    return {'trades':len(done),'wins':sum(a['pnl']>0 for a in done),'filtered':filtered,'other_skipped':skipped,'return_pct':round((cash/20000-1)*100,2),'max_daily_drawdown_pct':round(drawdown,2),'avg_invested_pct':round(100*sum(util)/len(util),1) if util else None,'missing_price_position_days':missing,'first_date':ds[0] if ds else None,'last_date':ds[-1] if ds else None}

out={'cutoff_signal_date':cut,'method':'70/30 chronological unique signal dates; straddling trades excluded; each segment resets to 20000 SEK; indicative daily close valuation; fixed USD/SEK 10; exploratory holdout, not truly untouched because earlier model development used full history','results':{}}
for part in ('development','holdout'):
 out['results'][part]={}
 for mode in ('A','B'):
  out['results'][part][mode]={rule:simulate(mode,rule,part) for rule in ('none','ema200','ema50_ema200')}
Path('filter_validation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved filter_validation.json; cutoff:',cut)
