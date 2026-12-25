 
# ♟️ Chess Insights

> **A tiny pre-game check: play now, take a breather, or find your sweet spot.**

Chess Insights reads a Chess.com player's recent games in the selected time
control and gives a personalized play-or-pause call, an approximate win/draw/loss
mix for five similar games, and their strongest local time window when there is
enough history. The forecast uses up to 20 recent results and rating context; it
is a rough estimate, not a promise about a specific opponent. Switch between
dark and light themes and watch a knight tour the board while the forecast loads.

## Run locally

```bash
pip install -r requirements_streamlit.txt
streamlit run streamlit_app.py
```

Enter a Chess.com username or profile link, choose a time control, and press
**Shake the ball**. Timestamps use the timezone reported by the browser, with
UTC as a fallback. Game data comes from Chess.com's [public API](https://www.chess.com/announcements/view/published-data-api)
and is cached by the app for one hour; no personal data is stored.

Elo-style ratings estimate expected points (wins count as 1, draws as ½), not a
standalone win probability. The forecast combines that rating baseline against
recent opponents with the player's own recent draw rate and results. A future
opponent's rating, color, and form can change the outcome.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Data | Chess.com public API |
| App | Streamlit |
| Language | Python |
| Timezone | Automatically detected from the browser |
| Design | Animated chessboard and crystal-ball loader; dark and light themes |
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
