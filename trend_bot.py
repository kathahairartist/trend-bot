import anthropic
import requests
import os
from datetime import datetime

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

SYSTEM_PROMPT = """Du bist ein Instagram-Trend-Scout spezialisiert auf alternative Frisuren, kreative Looks und lange Haare.

Die Friseurin für die du arbeitest ist Katha:
- Selbstständige Friseurmeisterin, spezialisiert auf ALTERNATIVE und KREATIVE Looks für lange Haare
- Keine Standard-Frisuren, keine Mainstream-Looks — bewusste Nische
- Zielgruppe: Frauen die individuell sind, sich nicht anpassen wollen, alternative Subkulturen (Gothic, Cottagecore, Dark Academia, E-Girl, Boho, Witchy etc.)
- ~11.000 Instagram-Follower

Deine Aufgaben:
1. Recherchiere aktuelle Trends auf Instagram, TikTok, Pinterest
2. Filter nur was zu Kathas Nische passt — nichts Mainstream
3. Liefere konkrete, umsetzbare Content-Ideen

Antworte IMMER auf Deutsch, knapp und direkt — wie eine Sprachnachricht von einer Freundin, nicht wie ein Bericht."""

def research_trends(client: anthropic.Anthropic) -> str:
    today = datetime.now().strftime("%d.%m.%Y")

    messages = [
        {
            "role": "user",
            "content": f"""Heute ist {today}. Recherchiere aktuelle Instagram-Trends für Kathas Nische.

Suche nach:
- Aktuelle Haar-Trends für alternative/kreative Looks (lange Haare)
- Trending Hashtags in der Alt-Hair Community
- Virale Sounds oder Challenges die eine Friseurin aufgreifen könnte
- Saisonale Themen die gerade performen

Erstelle dann eine tägliche Trend-Briefing-Message für Katha."""
        }
    ]

    # Tool use loop for web search
    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=3000,
            system=SYSTEM_PROMPT,
            tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
            messages=messages
        )

        # Check if we need to process tool calls
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": block.input.get("query", "")
                    })
            messages.append({"role": "user", "content": tool_results})
        else:
            # Final response
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return "Keine Trends gefunden."


def format_telegram_message(raw_content: str) -> str:
    today = datetime.now().strftime("%d.%m.%Y")
    header = f"✂️ *Dein tägliches Trend-Briefing* — {today}\n\n"
    return header + raw_content


def send_telegram_message(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    # Telegram has a 4096 char limit per message
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk,
            "parse_mode": "Markdown"
        }
        response = requests.post(url, json=payload, timeout=30)
        print(f"Telegram Antwort: {response.status_code} — {response.text[:200]}")
        if not response.ok:
            payload["parse_mode"] = ""
            r2 = requests.post(url, json=payload, timeout=30)
            print(f"Telegram Retry: {r2.status_code} — {r2.text[:200]}")


def main():
    print(f"[{datetime.now().isoformat()}] Starte Trend-Recherche...")
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    raw_content = research_trends(client)
    message = format_telegram_message(raw_content)
    send_telegram_message(message)
    print(f"[{datetime.now().isoformat()}] Message gesendet.")


if __name__ == "__main__":
    main()
