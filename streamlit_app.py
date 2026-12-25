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

light_mode = bool(st.session_state.get("light_mode", False))
PALETTES = {
    "dark": {
        "page": "#14231f", "panel": "#1d332b", "text": "#edf1e5",
        "muted": "#afbdad", "line": "#3d5948", "tile_a": "#d7e3c7",
        "tile_b": "#45664f", "accent": "#f0bf62", "button_text": "#1c2c22",
        "input": "#1d332b",
    },
    "light": {
        "page": "#eaf0e9", "panel": "#f8faf4", "text": "#1d362e",
        "muted": "#5c7164", "line": "#c8d5c8", "tile_a": "#f2f1df",
        "tile_b": "#a7c0a7", "accent": "#795016", "button_text": "#f8faf4",
        "input": "#f8faf4",
    },
}
colors = PALETTES["light" if light_mode else "dark"]
st.markdown(f"""
<style>
    :root {{ color-scheme: {'light' if light_mode else 'dark'}; }}
    .stApp, [data-testid="stAppViewContainer"] {{
        background: {colors['page']} !important;
        color: {colors['text']};
    }}
    [data-testid="stHeader"] {{ background: transparent; }}
    .block-container {{ max-width: 900px; padding: 2.2rem 1.5rem 4rem; }}
    h1, h2, h3, p, label {{ color: {colors['text']}; }}
    h1, h2, h3 {{ font-family: 'Trebuchet MS', 'Arial Rounded MT Bold', sans-serif; letter-spacing: -.045em; }}
    .brandmark {{ display:flex; align-items:center; gap:.6rem; padding-top:.4rem; color:{colors['text']}; font:700 1.05rem 'Trebuchet MS',sans-serif; }}
    .brand-glyph {{ display:grid; place-items:center; width:2rem; height:2rem; border-radius:9px; background:{colors['accent']}; color:{colors['button_text']}; font-size:1.3rem; }}
    .hero-grid {{ display:grid; grid-template-columns:minmax(0,1.15fr) minmax(240px,.85fr); align-items:center; gap:2rem; margin:2rem 0 1.6rem; }}
    .hero-copy {{ color:{colors['muted']}; font-size:1.05rem; line-height:1.65; max-width:35rem; margin-top:.9rem; }}
    .hero-kicker {{ color:{colors['accent']}; font-size:.9rem; margin-bottom:.7rem; }}
    .hero-title {{ color:{colors['text']}; font:700 clamp(2.7rem,7vw,4.65rem)/.98 'Trebuchet MS','Arial Rounded MT Bold',sans-serif; letter-spacing:-.065em; margin:0; }}
    .board-stage {{ position:relative; box-sizing:border-box; width:min(100%,300px); aspect-ratio:1; justify-self:end; border:1px solid {colors['line']}; border-radius:19px; background:{colors['panel']}; box-shadow:0 18px 45px rgba(0,0,0,.12); }}
    .board-grid {{ display:grid; grid-template-columns:repeat(5,1fr); grid-template-rows:repeat(5,1fr); width:100%; height:100%; overflow:hidden; border-radius:17px; }}
    .board-square {{ background:{colors['tile_a']}; }}
    .board-square.dark {{ background:{colors['tile_b']}; }}
    .knight-piece {{ position:absolute; left:0; top:0; width:20%; height:20%; display:grid; place-items:center; color:{colors['accent']}; font-size:clamp(2.2rem,7vw,3.5rem); line-height:1; filter:drop-shadow(0 5px 4px rgba(0,0,0,.22)); animation:knight-tour 12s ease-in-out infinite; will-change:transform; }}
    .board-note {{ position:absolute; bottom:-1.6rem; right:.2rem; color:{colors['muted']}; font-size:.72rem; }}
    @keyframes knight-tour {{
        0%,100% {{ transform:translate(0,400%); }}
        10% {{ transform:translate(100%,200%); }}
        20% {{ transform:translate(300%,300%); }}
        30% {{ transform:translate(400%,100%); }}
        40% {{ transform:translate(200%,0); }}
        50% {{ transform:translate(0,100%); }}
        60% {{ transform:translate(100%,300%); }}
        70% {{ transform:translate(300%,400%); }}
        80% {{ transform:translate(400%,200%); }}
        90% {{ transform:translate(200%,300%); }}
    }}
    .stForm {{ border:0 !important; padding:0 !important; background:transparent !important; }}
    .stTextInput input {{ min-height:3.2rem; background:{colors['input']}; color:{colors['text']}; border:1px solid {colors['line']}; border-radius:10px; }}
    .stTextInput input:focus {{ border-color:{colors['accent']}; box-shadow:0 0 0 1px {colors['accent']}; }}
    .stFormSubmitButton button {{ min-height:3.2rem; border:0; border-radius:10px; background:{colors['accent']}; color:{colors['button_text']}; font-weight:700; transition:transform .16s ease, filter .16s ease; }}
    .stFormSubmitButton button:hover {{ background:{colors['accent']}; color:{colors['button_text']}; filter:brightness(1.08); transform:translateY(-2px); }}
    .stFormSubmitButton button:focus-visible, .stTextInput input:focus-visible, input:focus-visible {{ outline:3px solid {colors['accent']}; outline-offset:3px; }}
    div[data-testid="stRadio"] > label {{ display:none; }}
    div[data-testid="stRadio"] [role="radiogroup"] {{ gap:.5rem; flex-wrap:wrap; }}
    div[data-testid="stRadio"] label {{ background:{colors['panel']}; border:1px solid {colors['line']}; border-radius:999px; padding:.35rem .8rem; }}
    div[data-testid="stRadio"] label:has(input:checked) {{ border-color:{colors['accent']}; }}
    .forecast-note {{ margin-top:1.4rem; padding:1.15rem 1.3rem; border:1px solid {colors['line']}; border-radius:14px; background:{colors['panel']}; color:{colors['muted']}; line-height:1.6; }}
    .forecast-note strong {{ color:{colors['text']}; }}
    .sample-note {{ color:{colors['muted']}; font-size:.8rem; margin-top:.9rem; }}
    [data-testid="stToggle"] label {{ color:{colors['text']}; font-size:.8rem; }}
    [data-testid="stAlert"] {{ border-radius:12px; }}
    @media (max-width:680px) {{ .block-container {{ padding:1.2rem 1rem 3rem; }} .hero-grid {{ grid-template-columns:1fr; gap:1.25rem; margin-top:1.4rem; }} .board-stage {{ width:min(72vw,270px); justify-self:center; }} .hero-title {{ font-size:clamp(2.65rem,13vw,4rem); }} }}
    @media (prefers-reduced-motion:reduce) {{ *,*::before,*::after {{ scroll-behavior:auto !important; animation:none !important; transition:none !important; }} .knight-piece {{ transform:translate(300%,200%); }} }}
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
header_brand, header_theme = st.columns([3, 2])
with header_brand:
    st.markdown('<div class="brandmark"><span class="brand-glyph">♞</span><span>Chess weather</span></div>', unsafe_allow_html=True)
with header_theme:
    st.toggle("Light / dark", key="light_mode")

hero_slot = st.empty()
with st.form("player_search", clear_on_submit=False):
    input_col, button_col = st.columns([3.2, 1.3], vertical_alignment="bottom")
    with input_col:
        username_input = st.text_input(
            "Chess.com username",
            placeholder="Your Chess.com username",
            label_visibility="collapsed",
            key="player_input",
        )
    with button_col:
        search = st.form_submit_button(
            "Check my luck",
            type="primary",
            use_container_width=True,
        )
    selected_time_class = st.radio(
        "Game type",
        ["rapid", "blitz", "bullet", "daily"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
        key="game_type_input",
    )

if search:
    cleaned_username = clean_username(username_input)
    if cleaned_username:
        st.session_state["player_query"] = cleaned_username
        st.session_state["player_time_class"] = selected_time_class
        st.session_state.pop("player_query_error", None)
    else:
        st.session_state["player_query_error"] = (
            "That username looks off. Try 3–25 letters, numbers, underscores, or hyphens."
        )

username = st.session_state.get("player_query")
time_class = st.session_state.get("player_time_class", "rapid")
recommendation = None
best_window = None
page_error = st.session_state.get("player_query_error")

if username and not page_error:
    try:
        tz_label = st.context.timezone
    except (AttributeError, RuntimeError):
        tz_label = None
    tz_label = tz_label or "UTC"
    player_tz = get_tz(tz_label)

    status = check_player(username)
    if status == 404:
        page_error = f"Could not find {username} on Chess.com. Check the spelling and try again."
    elif status != 200:
        page_error = "Chess.com is not answering right now. Try again in a little while."
    else:
        with st.spinner("The knight is checking the forecast..."):
            raw_games = fetch_all_games(username, 6)
        if not raw_games:
            page_error = f"No games found for {username} yet. Go make a little chess history, then check back."
        else:
            games = get_games(raw_games, username, time_class, tz_label, rated_only=False)
            if not games:
                page_error = f"No {time_class} games found in the last six months. Try another game type."
            else:
                recommendation = play_recommendation(games, datetime.now(player_tz))
                best_window = best_time(games)

if recommendation:
    headline, copy = recommendation
    kicker = f"The forecast for @{_html.escape(username)}"
    best_time_html = (
        f'<div class="forecast-note"><strong>Your sweet spot:</strong> '
        f'{block_label(best_window["hour"])} local time; '
        f'{best_window["score"]:.0f}% score in {best_window["games"]} games.</div>'
        if best_window else
        '<div class="forecast-note"><strong>Still gathering clues.</strong> '
        'A few more games will help me find your personal best time.</div>'
    )
    basis_html = f'<div class="sample-note">Based on recent {time_class} games · local time is automatic</div>'
else:
    headline = "Is it your lucky hour?"
    copy = "Drop in your Chess.com name. The knight will check your recent form and find when you play sharpest."
    kicker = "Your personal chess forecast"
    best_time_html = ""
    basis_html = ""

board_squares = "".join(
    f'<span class="board-square{" dark" if (row + col) % 2 else ""}'
    f'" aria-hidden="true"></span>'
    for row in range(5)
    for col in range(5)
)
hero_slot.markdown(
    f'<div class="hero-grid">'
    f'<div><div class="hero-kicker">{kicker}</div>'
    f'<h1 class="hero-title">{_html.escape(headline)}</h1>'
    f'<p class="hero-copy">{_html.escape(copy)}</p>'
    f'{best_time_html}{basis_html}</div>'
    f'<div class="board-stage" role="img" aria-label="A knight hops through a small chessboard">'
    f'<div class="board-grid">{board_squares}</div>'
    f'<div class="knight-piece" aria-hidden="true">♞</div>'
    f'<span class="board-note">knight on a little adventure</span>'
    f'</div></div>',
    unsafe_allow_html=True,
)

if page_error:
    if st.session_state.get("player_query_error"):
        st.warning(page_error)
    else:
        st.info(page_error)
