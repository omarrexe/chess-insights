"""
Chess Insights — Streamlit App
3 purely metadata-based analyses. No engine. No noise.

v2 — accuracy + usefulness pass
"""

import html as _html
import math
import re
import time as time_mod
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests
import streamlit as st

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Chess Clock — Play now?",
    page_icon="♟️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    :root { color-scheme: dark; }
    .stApp { background: #101713; color: #f3f0e5; }
    .block-container { max-width: 680px; padding: 4rem 1.5rem 3rem; }
    h1, h2, h3 { color: #f3f0e5; letter-spacing: -0.045em; }
    .masthead { color: #a5ad9e; font-size: .86rem; letter-spacing: .02em; }
    .brand-mark { color: #b8d98b; font-size: 1.15rem; margin-right: .45rem; }
    .hero { margin: 3.2rem 0 2.5rem; }
    .hero-kicker { color: #b8d98b; font-size: .9rem; margin-bottom: .85rem; }
    .hero h1 { font-size: clamp(3rem, 10vw, 5rem); line-height: .98; margin: 0; }
    .hero-copy { color: #b6bdaf; font-size: 1.08rem; line-height: 1.65; margin-top: 1rem; max-width: 34rem; }
    .time-note { border-top: 1px solid #344238; margin-top: 2rem; padding-top: 1.2rem; color: #c7cebf; font-size: 1rem; }
    .time-note strong { color: #d9efa9; }
    .basis { color: #8f9a8c; font-size: .8rem; margin-top: 1.1rem; }
    .stTextInput input { background: #19231d; border: 1px solid #435247; color: #f3f0e5; border-radius: 8px; min-height: 3.1rem; }
    .stTextInput input:focus { border-color: #b8d98b; box-shadow: 0 0 0 1px #b8d98b; }
    .stButton button, .stFormSubmitButton button { min-height: 3.1rem; border-radius: 8px; background: #b8d98b; color: #172017; border: 0; font-weight: 700; }
    .stButton button:hover, .stFormSubmitButton button:hover { background: #cee9a7; color: #172017; }
    .stButton button:focus-visible, .stFormSubmitButton button:focus-visible, .stTextInput input:focus-visible { outline: 3px solid #f2d77a; outline-offset: 3px; }
    div[data-testid="stRadio"] > label { display: none; }
    div[data-testid="stRadio"] [role="radiogroup"] { gap: .45rem; }
    div[data-testid="stRadio"] label { background: #19231d; border: 1px solid #344238; border-radius: 6px; padding: .35rem .75rem; }
    div[data-testid="stRadio"] label:has(input:checked) { border-color: #b8d98b; color: #d9efa9; }
    div[data-testid="stAlert"] { border-radius: 8px; }
    @media (max-width: 600px) { .block-container { padding: 2rem 1rem; } .hero { margin: 2.4rem 0 2rem; } }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; animation-duration: .01ms !important; transition-duration: .01ms !important; } }
</style>
""", unsafe_allow_html=True)

# ─── Constants ───────────────────────────────────────────────────────────────
HEADERS = {"User-Agent": "Chess Insights App (github.com/omarrrexe)"}

SESSION_GAP_SECONDS = 45 * 60          # gap that separates two sessions
MIN_PLIES = 1                          # skip 0-move (auto-aborted) games

LOSS_RESULTS = {"checkmated", "resigned", "timeout", "abandoned", "lose", "ruleviolation"}

# Robust SAN matcher (piece moves, pawn moves incl. promotion, castling)
SAN_RE = re.compile(
    r'(?:[NBRQK][a-h1-8]{0,2}x?[a-h][1-8]'
    r'|[a-h](?:[a-h])?x?[a-h]?[1-8](?:=[NBRQ])?'
    r'|O-O(?:-O)?)[+#]?'
)


# ─── Small helpers ───────────────────────────────────────────────────────────
def get_tz(name: str):
    try:
        return ZoneInfo(name)
    except Exception:
        return timezone.utc

def fmt_h(h: int) -> str:
    h %= 24
    if h == 0:  return "12 AM"
    if h < 12:  return f"{h} AM"
    if h == 12: return "12 PM"
    return f"{h-12} PM"

def block_label(h: int) -> str:
    return f"{fmt_h(h)} – {fmt_h((h+3) % 24)}"

def pts(g: dict) -> float:
    """Score: win = 1, draw = ½, loss = 0."""
    return 1.0 if g["won"] else (0.5 if g["drew"] else 0.0)

def prate(gs: list) -> float:
    return sum(pts(g) for g in gs) / len(gs) if gs else 0.0

def wilson_lo(p: float, n: int, z: float = 1.96) -> float:
    """Wilson lower bound — ranks rates without trusting tiny samples."""
    if n == 0: return 0.0
    denom  = 1 + z*z/n
    centre = p + z*z/(2*n)
    adj    = z * math.sqrt((p*(1-p) + z*z/(4*n)) / n)
    return max(0.0, (centre - adj) / denom)

def expected_score(p_rating: int, o_rating: int) -> float:
    """Elo expected score against a given opponent."""
    if not p_rating or not o_rating: return 0.5
    return 1 / (1 + 10 ** ((o_rating - p_rating) / 400))

def count_plies(pgn: str) -> int:
    """Accurately count half-moves from PGN movetext."""
    if not pgn: return 0
    body = pgn.split("\n\n", 1)
    mt = body[1] if len(body) == 2 else body[0]
    mt = re.sub(r"\{[^}]*\}", " ", mt)   # {comments}
    mt = re.sub(r";[^\n]*",    " ", mt)  # line comments
    mt = re.sub(r"\$\d+",      " ", mt)  # NAGs
    mt = re.sub(r"\b\d+\.*",   " ", mt)  # move numbers (incl. 12...)
    return len(SAN_RE.findall(mt))

def month_key(url: str):
    m = re.search(r"/(\d{4})/(\d{1,2})$", url)
    return (int(m.group(1)), int(m.group(2))) if m else None

def http_json(url: str, retries: int = 3):
    """GET with retry/backoff. Returns (data, status)."""
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 200:
                return r.json(), 200
            if r.status_code == 429:               # rate limited
                time_mod.sleep(1.5 * (attempt + 1))
                continue
            return None, r.status_code
        except (requests.RequestException, ValueError):
            time_mod.sleep(0.5 * (attempt + 1))
    return None, 0

def clean_username(raw: str) -> str:
    s = raw.strip()
    if "chess.com/" in s.lower():                 # accept pasted profile URLs
        s = s.rstrip("/").split("/")[-1]
    s = s.lstrip("@").strip().lower()
    return s if re.fullmatch(r"[a-z0-9_-]{3,25}", s) else ""

# ─── Chess.com fetchers ──────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def check_player(username: str) -> int:
    _, status = http_json(f"https://api.chess.com/pub/player/{username}")
    return status

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_all_games(username: str, months: int) -> list[dict]:
    """Fetch games for the last `months` months (0 = all). Cached 1 hour."""
    data, status = http_json(f"https://api.chess.com/pub/player/{username}/games/archives")
    if status != 200 or not data:
        return []
    urls = data.get("archives") or []

    if months > 0:  # only fetch archive months inside the window
        now = datetime.now(timezone.utc)
        idx = now.year * 12 + (now.month - 1) - months
        cy, cm = divmod(idx, 12)
        cutoff = (cy, cm + 1)
        urls = [u for u in urls if (month_key(u) or cutoff) >= cutoff]

    if not urls:
        return []

    all_games = []
    progress = st.progress(0.0, text="Fetching games from Chess.com…")
    for i, url in enumerate(urls):
        data, status = http_json(url)
        if status == 200 and data:
            all_games.extend(data.get("games") or [])
        progress.progress((i + 1) / len(urls),
                          text=f"Fetching… {i+1}/{len(urls)} months")
        time_mod.sleep(0.05)  # be polite to the API
    progress.empty()
    return all_games

# ─── Parse a single game ──────────────────────────────────────────────────────
def parse_game(game: dict, username: str, tz) -> dict | None:
    white, black = game.get("white", {}), game.get("black", {})
    wname = white.get("username", "").lower()
    bname = black.get("username", "").lower()

    if wname == username:
        color, me, opp = "white", white, black
    elif bname == username:
        color, me, opp = "black", black, white
    else:
        return None

    result_str = me.get("result", "") or ""
    opp_result = opp.get("result", "") or ""
    won   = result_str == "win"
    lost_ = (opp_result == "win") or (result_str in LOSS_RESULTS)
    drew  = not won and not lost_

    pgn = game.get("pgn", "") or ""
    plies = count_plies(pgn)
    if plies < MIN_PLIES:            # auto-aborted game → not real data
        return None

    end_ts = game.get("end_time") or 0
    dt = datetime.fromtimestamp(end_ts, tz) if end_ts else None


    return {
        "end_time": end_ts, "dt": dt, "color": color,
        "won": won, "drew": drew, "lost": lost_, "result": result_str,
        "time_class": game.get("time_class", ""),
        "rules": game.get("rules", "chess"),
        "rated": game.get("rated", True),
    }

def tag_sessions(games: list[dict]):
    """Mark session id, index within session, and prior consecutive losses."""
    prev_t, sid, sidx, streak = None, 0, 0, 0
    for g in games:
        t = g["end_time"]
        if prev_t is None or t - prev_t > SESSION_GAP_SECONDS:
            sid += 1; sidx = 1; streak = 0
        g["sidx"] = sidx
        g["prior_loss_streak"] = streak
        streak = streak + 1 if g["lost"] else 0
        sidx += 1; prev_t = t

def get_games(raw: list, username: str, time_class: str,
              tz_label: str, rated_only: bool) -> list[dict]:
    tz = get_tz(tz_label)
    games = []
    for g in raw:
        p = parse_game(g, username, tz)
        if not p: continue
        if p["time_class"] != time_class:  continue
        if p["rules"] != "chess":          continue   # exclude variants
        if rated_only and not p["rated"]: continue
        games.append(p)
    games.sort(key=lambda g: g["end_time"])
    tag_sessions(games)
    return games

# Recent form and play-time recommendation
def best_time(games: list[dict]) -> dict:
    blocks = defaultdict(lambda: [0, 0.0])
    for game in games:
        if not game["dt"]:
            continue
        block = (game["dt"].hour // 3) * 3
        blocks[block][0] += 1
        blocks[block][1] += pts(game)
    eligible = {hour: values for hour, values in blocks.items() if values[0] >= 5}
    if not eligible:
        return {}
    hour, (count, score) = max(
        eligible.items(),
        key=lambda item: wilson_lo(item[1][1] / item[1][0], int(item[1][0])),
    )
    return {"hour": hour, "games": count, "score": score / count * 100}


def play_recommendation(games: list[dict], now: datetime) -> tuple[str, str]:
    recent = [game for game in games if game["end_time"] >= now.timestamp() - 7 * 86400]
    if len(recent) >= 5:
        score = prate(recent)
        if score < 0.38:
            return ("Take a tiny timeout.", "Your last few games look a little cursed. Go touch grass; the pawns will wait.")
        if score >= 0.58:
            return ("The board is calling.", "You have been playing well lately. Queue up while the good decisions are still warm.")
        return ("One game? Why not.", "Your recent form looks steady. Stretch first; dramatic flag-falls are optional.")
    if games and games[-1]["end_time"] >= now.timestamp() - 45 * 60:
        return ("You just played. Breathe.", "Take a short break, hydrate, and let that last game leave the building.")
    return ("Ready when you are.", "Not enough recent games to read your form yet. Play one and I will get a feel for your timing.")


# Main app
st.markdown('<div class="masthead"><span class="brand-mark">&#9823;</span>Chess, with better timing</div>', unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="hero-kicker">A quick check before you queue</div><h1>Play now?</h1><div class="hero-copy">One honest answer from your recent games. No charts, no opening lectures, no post-game courtroom.</div></div>', unsafe_allow_html=True)

with st.form("player_search", clear_on_submit=False):
    username_input = st.text_input("Chess.com player", placeholder="Enter a Chess.com username", label_visibility="collapsed")
    search = st.form_submit_button("Check my timing", type="primary", use_container_width=True)

if not search:
    st.markdown('<div class="time-note">Find out whether your next game should be <strong>chess</strong> or <strong>a nap</strong>.</div>', unsafe_allow_html=True)
    st.stop()

time_class = st.radio("Game type", ["rapid", "blitz", "bullet", "daily"], index=0, horizontal=True, label_visibility="collapsed")
username = clean_username(username_input)
if not username:
    st.error("That username does not look right. Use 3 to 25 letters, numbers, underscores, or hyphens.")
    st.stop()

try:
    tz_label = st.context.timezone
except Exception:
    tz_label = None
if not tz_label:
    tz_label = "UTC"
player_tz = get_tz(tz_label)

status = check_player(username)
if status == 404:
    st.error(f"Could not find **{username}** on Chess.com. Check the spelling and try again.")
    st.stop()
if status != 200:
    st.error("Chess.com is not answering right now. Try again in a little while.")
    st.stop()

with st.spinner("Checking your recent games..."):
    raw_games = fetch_all_games(username, 6)
if not raw_games:
    st.info(f"No games found for **{username}** yet. Go make a little chess history, then check back.")
    st.stop()

games = get_games(raw_games, username, time_class, tz_label, rated_only=False)
if not games:
    st.info(f"No {time_class} games found for **{username}** in the last six months. Try another game type.")
    st.stop()

now = datetime.now(player_tz)
headline, copy = play_recommendation(games, now)
time_advice = best_time(games)
st.markdown(f'<div class="hero"><div class="hero-kicker">For @{_html.escape(username)}</div><h1>{_html.escape(headline)}</h1><div class="hero-copy">{_html.escape(copy)}</div></div>', unsafe_allow_html=True)
if time_advice:
    hour = time_advice["hour"]
    st.markdown(
        f'<div class="time-note">Your best window so far: <strong>{block_label(hour)}</strong> local time. '
        f'You scored {time_advice["score"]:.0f}% across {time_advice["games"]} games. '
        f'That is your personal sweet spot, not a chess prophecy.</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown('<div class="time-note">I need a few more games in the same time window before I can call your best time. For now, trust your coffee.</div>', unsafe_allow_html=True)
st.markdown(f'<div class="basis">Based on your recent {time_class} games; local time detected automatically</div>', unsafe_allow_html=True)
