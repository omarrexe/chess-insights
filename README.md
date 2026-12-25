 
# ♟️ Chess Insights

> **A tiny pre-game check: play now, take a breather, or find your sweet spot.**

Chess Insights reads a Chess.com player's recent games in the selected time
control and gives one
plain-language nudge, plus their strongest local time window when there is
enough history. No engine, charts, tables, losing patterns, or opening reports.

## Run locally

```bash
pip install -r requirements_streamlit.txt
streamlit run streamlit_app.py
```

Enter a Chess.com username and press **Check my timing**. Game timestamps are
shown in the timezone reported by the browser, with UTC as a fallback. The app
fetches public Chess.com game data and caches it for one hour; it does not store
personal data.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Data | Chess.com public API |
| App | Streamlit |
| Language | Python |
| DataFrame / charts | pandas |
| Engine | ❌ None needed |

---

## Quick Start (Streamlit)

```bash
# Install dependencies
pip install -r requirements_streamlit.txt

# Run app
streamlit run streamlit_app.py
```

Open the local URL shown by Streamlit (typically `http://localhost:8501`).

---

## Notes

- On some local Windows environments, install timezone database support:

```bash
pip install tzdata
```

- Data is fetched from Chess.com public endpoints and cached for 1 hour.
- No personal data is stored by this app.

---

*Built by [Omar](https://www.chess.com/member/omarrrexe) — turning game history into practical, weekly improvement signals.*
