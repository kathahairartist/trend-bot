# Katha's Instagram Trend Bot

Täglich eine Telegram-Message mit aktuellen Instagram-Trends und Content-Ideen für die Alt-Hair-Nische.

## Setup

### 1. Telegram Bot erstellen
1. BotFather öffnen → `/newbot`
2. Token kopieren
3. Bot anschreiben, dann `https://api.telegram.org/bot<TOKEN>/getUpdates` aufrufen → Chat-ID aus der Antwort kopieren

### 2. Anthropic API Key
1. `console.anthropic.com` → API Keys → Create Key

### 3. Railway Deployment

1. [railway.app](https://railway.app) → Account erstellen (GitHub Login empfohlen)
2. "New Project" → "Deploy from GitHub repo" (oder "Empty Project")
3. Wenn Empty Project: **"Add Service" → "GitHub Repo"** → diesen Ordner als Repo hochladen

**Alternativ via Railway CLI:**
```bash
npm install -g @railway/cli
railway login
railway init
railway up
```

4. In Railway → dein Service → **Variables** → diese 3 eintragen:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
   - `ANTHROPIC_API_KEY`

5. In Railway → **"Add Service" → "Cron Job"**:
   - Command: `python trend_bot.py`
   - Schedule: `0 8 * * *` (täglich 8:00 Uhr UTC = 9:00/10:00 Uhr DE)

## Lokaler Test

```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="dein_token"
export TELEGRAM_CHAT_ID="deine_id"
export ANTHROPIC_API_KEY="dein_key"
python trend_bot.py
```

## Cron Schedule anpassen

`0 8 * * *` = täglich 8:00 UTC (= 9 Uhr MEZ / 10 Uhr MESZ)

Für 7 Uhr morgens: `0 6 * * *`
