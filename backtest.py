import json,math
from pathlib import Path
import pandas as pd
D=json.loads(Path('data.json').read_text(encoding='utf-8'))
FEE=.001;SLIP=.001;HOLD=10
results=[];trades=[]
for sym,group in pd.DataFrame(D['rows']).groupby('symbol'):
 a=group.sort_values('date').reset_index(drop=True).copy()
 if len(a)<100:continue
 c=a.close;a['e20']=c.ewm(span=20,adjust=False).mean();a['e50']=c.ewm(span=50,adjust=False).mean()
 d=c.diff();g=d.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();l=(-d.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean();a['rsi']=100-100/(1+g/l.replace(0,float('nan')))
 tr=pd.concat([a.high-a.low,(a.high-c.shift()).abs(),(a.low-c.shift()).abs()],axis=1).max(axis=1)
 a['atr']=tr.rolling(14).mean();a['rv']=a.volume/a.volume.shift(1).rolling(20).mean();a['hi20']=c.rolling(20).max()
 last_exit={'A':-1,'B':-1};own=[]
 for i in range(60,len(a)-1):
  
  r=a.iloc[i]
  if not all(math.isfinite(float(r[k])) for k in ('rsi','atr','rv','hi20')) or r.atr<=0:continue
  B=r.close>r.e20 and r.close>r.e50 and 55<=r.rsi<=75 and r.rv>=1.3 and r.close>=.98*r.hi20
  A=r.close>r.e20>r.e50 and 45<=r.rsi<=65 and r.rv>=.8
  if not A and not B:continue
  for mode in ('A','B'):
   if not (A if mode=='A' else B) or i<=last_exit[mode]:continue
   mult=2 if mode=='B' else 1.5;R=2.5 if mode=='B' else 2
   j=i+1;entry=float(a.iloc[j].open)*(1+SLIP);risk=float(r.atr)*mult
   if entry<=0 or risk<=0 or entry-risk<=0:continue
   stop=entry-risk;target=entry+R*risk;end=min(j+HOLD-1,len(a)-1);price=None;reason='Tid'
   for k in range(j,end+1):
    day=a.iloc[k]
    if day.open<=stop:price=float(day.open);reason='Gap stopp';end=k;break
    if day.open>=target:price=float(day.open);reason='Gap mål';end=k;break
    if day.low<=stop:price=stop;reason='Stopp';end=k;break
    if day.high>=target:price=target;reason='Mål';end=k;break
   if price is None:price=float(a.iloc[end].close)
   ret=(price*(1-SLIP)/entry-1-2*FEE)*100
   t=dict(symbol=sym,name=D['universe'][sym]['name'],market=D['universe'][sym]['market'],strategy=mode,entry_price=round(entry,6),stop_price=round(stop,6),signal_date=str(r.date),entry_date=str(a.iloc[j].date),exit_date=str(a.iloc[end].date),return_pct=round(ret,3),reason=reason)
   own.append(t);trades.append(t);last_exit[mode]=end
 for mode in ('A','B'):
  xx=[t['return_pct']/100 for t in own if t['strategy']==mode]
  if not xx:continue
  eq=1;peak=1;dd=0
  for v in xx:eq*=1+v;peak=max(peak,eq);dd=min(dd,eq/peak-1)
  wins=[v for v in xx if v>0];loss=[v for v in xx if v<=0]
  results.append(dict(symbol=sym,name=D['universe'][sym]['name'],market=D['universe'][sym]['market'],strategy=mode,trades=len(xx),win_rate=round(len(wins)/len(xx)*100,1),avg_return_pct=round(sum(xx)/len(xx)*100,2),compounded_pct=round((eq-1)*100,2),max_drawdown_pct=round(dd*100,2),profit_factor=round(sum(wins)/-sum(loss),2) if sum(loss)<0 else None))
Path('backtest.json').write_text(json.dumps(dict(generated_at=D['fetched_at'],results=results,trades=trades,assumptions='Signal på stängning; köp nästa öppning; stop före mål samma dag; 10 dagars max; 0,1 % avgift och 0,1 % slippage per sida; en position per aktie; ej gemensam portfölj'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('Backtest',len(trades),'affärer')
