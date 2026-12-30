# Martins Swingtrading Dashboard

För GitHub-användare `marre0314`. Installationsfri webbversion.

1. Ladda upp `index.html`, `fetch_prices.py`, `requirements.txt` och `.github/workflows/update.yml` till ditt repository, med samma sökvägar. Via GitHub kan du skapa workflowfilen med Add file > Create new file och skriva `.github/workflows/update.yml` som filnamn.
2. Under Settings > Actions > General: tillåt Read and write permissions för workflow om det behövs.
3. Under Actions: kör "Uppdatera marknadsdata" manuellt via Run workflow. Kontrollera att `data.json` skapas.
4. Under Settings > Pages: välj Deploy from a branch, main, /(root).
5. Öppna https://marre0314.github.io/martins-swingtrading-dashboard/

Schemalagd uppdatering vardagar 23:35 UTC. GitHub kan fördröja körningar. Knappen Uppdatera signaler läser publicerad data.json, den startar INTE en ny datainsamling.

Ingen installation på din dator. Inga Avanza-uppgifter används. Repo/Pages kan vara publikt; publicera aldrig personliga innehav eller kontouppgifter. Yahoo/yfinance är en inofficiell datakälla för personlig forskning, utan garanterad tillgänglighet eller rätt att distribuera data. Kontrollera villkoren.

Köp/sälj/avvakta är regelbaserade bevakningar och har inte backtestats. Inga riktiga order skickas. Inga historiska avkastningslöften.
