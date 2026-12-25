 
# ♟️ Chess Insights

> **A tiny pre-game check: play now, take a breather, or find your sweet spot.**

Chess Insights reads a Chess.com player's recent games in the selected time
control and gives one playful forecast, plus their strongest local time window
when there is enough history. Switch between dark and light themes, and watch
a knight tour the board while you check your timing. No engine, charts, tables,
losing patterns, or opening reports.

## Run locally

```bash
pip install -r requirements_streamlit.txt
streamlit run streamlit_app.py
```

Enter a Chess.com username and press **Check my luck**. Game timestamps are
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
| Timezone | Automatically detected from the browser |
| Design | Animated chessboard, dark and light themes |
| Engine | None needed |

---

## Notes

- On some local Windows environments, install timezone database support:

```bash
pip install tzdata
```

- Data is fetched from Chess.com public endpoints and cached for 1 hour.
- No personal data is stored by this app.

---

*Built by [Omar](https://www.chess.com/member/omarrrexe) — helping chess players find their next good hour.*
