"""Publish informational index regime, never modify trading signals."""
import json
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd
import yfinance as yf
out={'updated_at':datetime.now(timezone.utc).isoformat(),'markets':{},'errors':{}}
for market,symbol,name in [('SE','^OMX','OMXS30'),('US','^GSPC','S&P 500')]:
    try:
        d=yf.download(symbol,period='3y',interval='1d',auto_adjust=True,progress=False,threads=False)
        if d.empty:raise ValueError('Ingen indexhistorik')
        close=d['Close'];close=close.iloc[:,0] if isinstance(close,pd.DataFrame) else close
        close=close.dropna()
        if len(close)<200:raise ValueError('Färre än 200 handelsdagar')
        e50=close.ewm(span=50,adjust=False).mean().iloc[-1]
        e200=close.ewm(span=200,adjust=False).mean().iloc[-1]
        last=float(close.iloc[-1]);date=str(close.index[-1].date())
        status='negative' if last<=e200 else ('positive' if e50>e200 else 'mixed')
        out['markets'][market]={'name':name,'symbol':symbol,'date':date,'close':round(last,4),'ema50':round(float(e50),4),'ema200':round(float(e200),4),'distance_ema200_pct':round((last/float(e200)-1)*100,2),'status':status}
    except Exception as exc:out['errors'][market]=str(exc)
if not out['markets']:raise RuntimeError('Ingen indexdata kunde hämtas: '+str(out['errors']))
Path('market_status.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('Market status:',list(out['markets']),'errors:',out['errors'])
