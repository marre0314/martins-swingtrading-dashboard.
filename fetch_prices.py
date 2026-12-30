import json,math
from pathlib import Path
from datetime import datetime,timezone
import yfinance as yf
U={'ABB.ST': {'name': 'ABB', 'market': 'SE'}, 'ADDT-B.ST': {'name': 'Addtech B', 'market': 'SE'}, 'ALFA.ST': {'name': 'Alfa Laval', 'market': 'SE'}, 'ASSA-B.ST': {'name': 'Assa Abloy B', 'market': 'SE'}, 'AZN.ST': {'name': 'AstraZeneca', 'market': 'SE'}, 'ATCO-A.ST': {'name': 'Atlas Copco A', 'market': 'SE'}, 'BOL.ST': {'name': 'Boliden', 'market': 'SE'}, 'EPI-A.ST': {'name': 'Epiroc A', 'market': 'SE'}, 'EQT.ST': {'name': 'EQT', 'market': 'SE'}, 'ERIC-B.ST': {'name': 'Ericsson B', 'market': 'SE'}, 'ESSITY-B.ST': {'name': 'Essity B', 'market': 'SE'}, 'EVO.ST': {'name': 'Evolution', 'market': 'SE'}, 'HM-B.ST': {'name': 'Hennes & Mauritz B', 'market': 'SE'}, 'HEXA-B.ST': {'name': 'Hexagon B', 'market': 'SE'}, 'INDU-C.ST': {'name': 'Industrivärden C', 'market': 'SE'}, 'INVE-B.ST': {'name': 'Investor B', 'market': 'SE'}, 'NIBE-B.ST': {'name': 'NIBE B', 'market': 'SE'}, 'NDA-SE.ST': {'name': 'Nordea', 'market': 'SE'}, 'SAAB-B.ST': {'name': 'Saab B', 'market': 'SE'}, 'SAND.ST': {'name': 'Sandvik', 'market': 'SE'}, 'SEB-A.ST': {'name': 'SEB A', 'market': 'SE'}, 'SKA-B.ST': {'name': 'Skanska B', 'market': 'SE'}, 'SKF-B.ST': {'name': 'SKF B', 'market': 'SE'}, 'SCA-B.ST': {'name': 'SCA B', 'market': 'SE'}, 'SHB-A.ST': {'name': 'Handelsbanken A', 'market': 'SE'}, 'SWED-A.ST': {'name': 'Swedbank A', 'market': 'SE'}, 'SOBI.ST': {'name': 'Swedish Orphan Biovitrum', 'market': 'SE'}, 'TEL2-B.ST': {'name': 'Tele2 B', 'market': 'SE'}, 'TELIA.ST': {'name': 'Telia Company', 'market': 'SE'}, 'VOLV-B.ST': {'name': 'Volvo B', 'market': 'SE'}, 'NVDA': {'name': 'Nvidia', 'market': 'US'}, 'AMD': {'name': 'AMD', 'market': 'US'}, 'MSFT': {'name': 'Microsoft', 'market': 'US'}, 'AAPL': {'name': 'Apple', 'market': 'US'}, 'TSLA': {'name': 'Tesla', 'market': 'US'}, 'PLTR': {'name': 'Palantir', 'market': 'US'}, 'AMZN': {'name': 'Amazon', 'market': 'US'}, 'GOOGL': {'name': 'Alphabet A', 'market': 'US'}, 'META': {'name': 'Meta', 'market': 'US'}, 'AVGO': {'name': 'Broadcom', 'market': 'US'}, 'MU': {'name': 'Micron', 'market': 'US'}, 'ASML': {'name': 'ASML', 'market': 'US'}, 'CRWD': {'name': 'CrowdStrike', 'market': 'US'}, 'PANW': {'name': 'Palo Alto Networks', 'market': 'US'}, 'TSM': {'name': 'Taiwan Semiconductor', 'market': 'US'}, 'GOOG': {'name': 'Alphabet C', 'market': 'US'}, 'NFLX': {'name': 'Netflix', 'market': 'US'}, 'ORCL': {'name': 'Oracle', 'market': 'US'}, 'ADBE': {'name': 'Adobe', 'market': 'US'}, 'CRM': {'name': 'Salesforce', 'market': 'US'}, 'INTC': {'name': 'Intel', 'market': 'US'}, 'QCOM': {'name': 'Qualcomm', 'market': 'US'}, 'AMAT': {'name': 'Applied Materials', 'market': 'US'}, 'LRCX': {'name': 'Lam Research', 'market': 'US'}, 'KLAC': {'name': 'KLA', 'market': 'US'}, 'UBER': {'name': 'Uber', 'market': 'US'}, 'SHOP': {'name': 'Shopify', 'market': 'US'}, 'COIN': {'name': 'Coinbase', 'market': 'US'}, 'SNOW': {'name': 'Snowflake', 'market': 'US'}, 'APP': {'name': 'AppLovin', 'market': 'US'}}
rows=[];errors=[];coverage={}
for sym,meta in U.items():
 try:
  h=yf.Ticker(sym).history(period='2y',interval='1d',auto_adjust=True)
  if h.empty:raise ValueError('Ingen historik')
  n=0
  for dt,r in h.iterrows():
   if dt.date()>=datetime.now(timezone.utc).date():continue
   v=[float(r[k]) for k in ('Open','High','Low','Close','Volume')]
   if not all(map(math.isfinite,v)) or min(v[:4])<=0 or v[4]<0:continue
   rows.append(dict(date=dt.date().isoformat(),symbol=sym,market=meta['market'],name=meta['name'],open=v[0],high=v[1],low=v[2],close=v[3],volume=v[4]));n+=1
  coverage[sym]=n
  if n<100:errors.append(f'{sym}: endast {n} dagar')
 except Exception as e:errors.append(f'{sym}: {str(e)[:80]}')
if sum(n>=100 for n in coverage.values())<30:raise RuntimeError('Otillräcklig datatäckning, behåller tidigare data')
Path('data.json').write_text(json.dumps(dict(rows=rows,universe=U,coverage=coverage,errors=errors,fetched_at=datetime.now(timezone.utc).isoformat(),source='Yahoo Finance via yfinance, inofficiell data',universe_as_of='2026-12-29'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('Hämtat',len(rows),'rader,',len(coverage),'aktier')
