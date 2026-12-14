# English Coach V1

**Your Personal Speaking Partner.** A voice and text English practice app. Speak or type in English and the AI coach answers like a friendly partner: it gently corrects important mistakes, adjusts difficulty, practises international business English, and explains in Bengali when you ask.

## Files

| File | What it does |
|---|---|
| `index.html` | The whole frontend: UI, CSS, chat, voice in/out, coach settings |
| `main.py` | FastAPI backend: serves the page, `POST /chat` calls OpenAI |
| `requirements.txt` | Python dependencies |
| `.replit` | Replit run configuration |

## Run locally

1. Install Python 3.9+ from https://www.python.org/downloads/ (tick **"Add Python to PATH"**).
2. In this folder:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your API key (never put it in the HTML or JS):
   - Windows PowerShell: `$env:OPENAI_API_KEY = "sk-..."`
   - macOS/Linux: `export OPENAI_API_KEY="sk-..."`
   - Optional: `AI_MODEL` (default `gpt-4o-mini`)
4. Start it:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```
5. Open http://localhost:8000 in **Chrome or Edge** and allow microphone access.

`localhost` counts as a secure origin, so the microphone works without HTTPS locally.

## Run on Replit

1. Create a **private** Python Repl and upload these files.
2. **Secrets** (lock icon): add `OPENAI_API_KEY`. Optionally add `AI_MODEL`.
3. Press **Run**. Open the web preview in a new tab (Replit serves it over HTTPS, so the mic works).

## Using it

- **🎙 Speak**: talk in English. When you stop, your words are sent automatically and the coach replies out loud.
- **Type**: press Enter to send, Shift+Enter for a new line.
- **Stop Voice**: stops the coach speaking.
- **Customize your coach**: write instructions in plain English. They are saved in this browser (`localStorage` key `coachPrefs`) and sent with every message.

Try: *"Let's practise a price negotiation with a supplier from Germany."*

## API

`POST /chat`
```json
{ "message": "Hello, I want to improve my English.", "instructions": "Correct my grammar politely.", "history": [] }
```
→ `{ "reply": "..." }`

The last 12 history messages are used, each cut to 4,000 characters.

| Status | Meaning |
|---|---|
| 503 | `Set OPENAI_API_KEY in Secrets first.` |
| 502 | `AI request failed. Check API access, model and billing.` (wrong key, no billing, bad model, network) |
| 400 | Empty message |

`GET /health` shows whether the key is set.

## Current limitations

- Each API call costs money (gpt-4o-mini is cheap, but it is not free).
- Voice is turn-based, not realtime streaming. Speech recognition works best in Chrome and Edge; Firefox has none, so it falls back to typing.
- Conversation history is kept only for the current page session. Refreshing clears it.
- The voice is `en-US`, so Bengali explanations show correctly as text but sound wrong when read aloud.
- **No login yet.** Do not share the public URL: anyone with it can spend your API credit.

## Roadmap

Login, persistent learning memory and profile, past conversations, daily practice, vocabulary and grammar-mistake revision, realtime voice, roleplay scenarios, pronunciation analysis, speaking evaluation, progress tracking, personalised recommendations.
