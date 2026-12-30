from pathlib import Path
from datetime import datetime,timezone
import json,math
import yfinance as yf
SYMBOLS={"VOLV-B.ST":"SE","INVE-B.ST":"SE","SAAB-B.ST":"SE","ATCO-A.ST":"SE","ABB.ST":"SE","ERIC-B.ST":"SE","SEB-A.ST":"SE","SWED-A.ST":"SE","SAND.ST":"SE","ASSA-B.ST":"SE","EVO.ST":"SE","HEXA-B.ST":"SE","SKF-B.ST":"SE","HM-B.ST":"SE","NDA-SE.ST":"SE","NVDA":"US","AMD":"US","MSFT":"US","AAPL":"US","TSLA":"US","PLTR":"US","AMZN":"US","GOOGL":"US","META":"US","AVGO":"US","MU":"US","ASML":"US","CRWD":"US","PANW":"US","TSM":"US"}
rows=[];errors=[]
for symbol,market in SYMBOLS.items():
 try:
  h=yf.Ticker(symbol).history(period='6mo',interval='1d',auto_adjust=True)
  if h.empty:raise ValueError('Ingen historik')
  for dt,r in h.iterrows():
   day=dt.date()
   if day>=datetime.now(timezone.utc).date():continue
   v=[float(r[k]) for k in ('Open','High','Low','Close','Volume')]
   if not all(map(math.isfinite,v)) or min(v[:4])<=0 or v[4]<0:continue
   rows.append(dict(date=day.isoformat(),symbol=symbol,market=market,open=v[0],high=v[1],low=v[2],close=v[3],volume=v[4]))
 except Exception as e:errors.append(symbol+': '+str(e)[:80])
if len(set(x['symbol'] for x in rows))<10:raise RuntimeError('För få tickers; ingen uppdatering publiceras.')
Path('data.json').write_text(json.dumps(dict(rows=rows,errors=errors,fetched_at=datetime.now(timezone.utc).isoformat(),source='Yahoo Finance via yfinance, inofficiell dagsdata'),ensure_ascii=False))
print('Rader:',len(rows),'fel:',len(errors))
