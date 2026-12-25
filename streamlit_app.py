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
    .search-intro {{ font:700 1rem 'Trebuchet MS',sans-serif; margin-bottom:.15rem; }}
    .search-hint {{ color:{colors['muted']}; font-size:.82rem; margin-bottom:.8rem; }}
    .stForm {{ border:1px solid {colors['line']} !important; border-radius:18px; padding:1rem 1.15rem .65rem !important; background:{colors['panel']} !important; box-shadow:0 12px 34px rgba(0,0,0,.08); }}
    .stTextInput input {{ min-height:3.3rem; background:{colors['input']}; color:{colors['text']}; border:1px solid {colors['line']}; border-radius:13px; font-size:1rem; }}
    .stTextInput input:focus {{ border-color:{colors['accent']}; box-shadow:0 0 0 1px {colors['accent']}; }}
    .stFormSubmitButton button {{ min-height:3.3rem; border:0; border-radius:13px; background:{colors['accent']}; color:{colors['button_text']}; font-weight:700; box-shadow:0 7px 18px rgba(190,137,47,.22); transition:transform .16s ease, filter .16s ease; }}
    .stFormSubmitButton button:hover {{ background:{colors['accent']}; color:{colors['button_text']}; filter:brightness(1.08); transform:translateY(-2px); }}
    .stFormSubmitButton button:focus-visible, .stTextInput input:focus-visible, input:focus-visible {{ outline:3px solid {colors['accent']}; outline-offset:3px; }}
    div[data-testid="stRadio"] > label {{ display:none; }}
    div[data-testid="stRadio"] [role="radiogroup"] {{ gap:.5rem; flex-wrap:wrap; }}
    div[data-testid="stRadio"] label {{ background:{colors['page']}; border:1px solid {colors['line']}; border-radius:999px; padding:.35rem .8rem; }}
    div[data-testid="stRadio"] label:has(input:checked) {{ border-color:{colors['accent']}; background:{colors['page']}; }}
    .loading-row {{ display:flex; align-items:center; gap:.8rem; padding:.9rem 1rem; color:{colors['muted']}; }}
    .loading-orb {{ display:grid; place-items:center; width:2.75rem; height:2.75rem; flex:none; border-radius:50%; color:{colors['button_text']}; background:radial-gradient(circle at 32% 25%, #fff4c7, {colors['accent']} 55%, #805323); font-size:1.35rem; box-shadow:0 0 0 5px rgba(240,191,98,.12),0 0 24px rgba(240,191,98,.28); animation:orb-pulse 1.35s ease-in-out infinite; }}
    .loading-title {{ color:{colors['text']}; font-weight:700; }}
    .loading-copy {{ color:{colors['muted']}; font-size:.82rem; margin-top:.15rem; }}
    @keyframes orb-pulse {{ 0%,100% {{ transform:scale(.96); box-shadow:0 0 0 4px rgba(240,191,98,.1),0 0 18px rgba(240,191,98,.2); }} 50% {{ transform:scale(1.06); box-shadow:0 0 0 8px rgba(240,191,98,.1),0 0 30px rgba(240,191,98,.4); }} }}
    [data-testid="stProgress"] [role="progressbar"] > div {{ background:{colors['accent']}; }}
    .forecast-card {{ margin-top:1.2rem; padding:1.2rem 1.35rem; border:1px solid {colors['line']}; border-radius:17px; background:{colors['panel']}; color:{colors['text']}; }}
    .forecast-heading {{ font:700 1.15rem 'Trebuchet MS',sans-serif; }}
    .forecast-subhead {{ color:{colors['muted']}; font-size:.84rem; margin:.2rem 0 .9rem; }}
    .forecast-counts {{ display:grid; grid-template-columns:repeat(3,1fr); gap:.65rem; padding:.8rem 0 1rem; }}
    .forecast-count {{ display:flex; flex-direction:column; gap:.15rem; }}
    .forecast-count strong {{ font:700 clamp(1.55rem,4vw,2.1rem)/1 'Trebuchet MS',sans-serif; color:{colors['text']}; }}
    .forecast-count span {{ color:{colors['muted']}; font-size:.8rem; }}
    .probability-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:.65rem; border-top:1px solid {colors['line']}; padding-top:.85rem; }}
    .probability {{ display:flex; flex-direction:column; gap:.3rem; }}
    .probability-label {{ display:flex; justify-content:space-between; gap:.25rem; font-size:.79rem; color:{colors['muted']}; }}
    .probability-label strong {{ color:{colors['text']}; }}
    .prob-track {{ height:5px; overflow:hidden; border-radius:10px; background:{colors['page']}; }}
    .prob-fill {{ height:100%; border-radius:inherit; background:{colors['accent']}; }}
    .forecast-caveat {{ color:{colors['muted']}; font-size:.76rem; line-height:1.5; margin:.9rem 0 0; }}
    .forecast-note {{ margin-top:1rem; padding:.85rem 1rem; border-left:3px solid {colors['accent']}; border-radius:0 12px 12px 0; background:{colors['panel']}; color:{colors['muted']}; line-height:1.55; }}
    .forecast-note strong {{ color:{colors['text']}; }}
    .sample-note {{ color:{colors['muted']}; font-size:.78rem; margin-top:.7rem; }}
    [data-testid="stToggle"] label {{ color:{colors['text']}; font-size:.8rem; }}
    [data-testid="stAlert"] {{ border-radius:12px; }}
    @media (max-width:680px) {{ .block-container {{ padding:1.2rem 1rem 3rem; }} .hero-grid {{ grid-template-columns:1fr; gap:1.25rem; margin-top:1.4rem; }} .board-stage {{ width:min(72vw,270px); justify-self:center; }} .hero-title {{ font-size:clamp(2.65rem,13vw,4rem); }} .stForm {{ padding:.9rem .8rem .5rem !important; }} .forecast-card {{ padding:1rem; }} }}
    @media (max-width:390px) {{ .forecast-counts,.probability-grid {{ gap:.35rem; }} .forecast-count span,.probability-label {{ font-size:.72rem; }} }}
    @media (prefers-reduced-motion:reduce) {{ *,*::before,*::after {{ scroll-behavior:auto !important; animation:none !important; transition:none !important; }} .knight-piece {{ transform:translate(300%,200%); }} .loading-orb {{ animation:none !important; }} }}
</style>
""", unsafe_allow_html=True)

# ─── Constants ───────────────────────────────────────────────────────────────
HEADERS = {"User-Agent": "Chess Insights App (github.com/omarrrexe)"}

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
def fetch_recent_games(username: str, time_class: str, target_games: int = 24) -> list[dict]:
    """Fetch newest matching monthly archives until there is enough history."""
    data, status = http_json(f"https://api.chess.com/pub/player/{username}/games/archives")
    if status != 200 or not data:
        return []

    urls = list(reversed(data.get("archives") or []))[:36]
    if not urls:
        return []

    recent_games = []
    progress = st.progress(0.0, text="Finding your recent games...")
    for index, url in enumerate(urls):
        archive, status = http_json(url)
        if status == 200 and archive:
            recent_games.extend(
                game for game in (archive.get("games") or [])
                if game.get("time_class") == time_class
                and game.get("rules", "chess") == "chess"
            )
        progress.progress(
            (index + 1) / len(urls),
            text=f"Checking recent history... {index + 1}/{len(urls)} archives",
        )
        if len(recent_games) >= target_games:
            break
        time_mod.sleep(0.05)

    progress.empty()
    return recent_games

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
        "player_rating": me.get("rating", 0) or 0,
        "opp_rating": opp.get("rating", 0) or 0,
    }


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
    return games

# Recent form and play-time forecast
def allocate_counts(probabilities: list[float], total: int) -> list[int]:
    """Round expected outcomes while keeping their total equal to `total`."""
    exact = [probability * total for probability in probabilities]
    counts = [math.floor(value) for value in exact]
    remainder = total - sum(counts)
    order = sorted(range(len(exact)), key=lambda i: exact[i] - counts[i], reverse=True)
    for index in order[:remainder]:
        counts[index] += 1
    return counts


def build_forecast(games: list[dict], horizon: int = 5) -> dict:
    """Estimate W/D/L rates for similar opponents from a player's last 20 games."""
    history = games[-20:]
    total = len(history)
    if total < 5:
        return {}

    wins = sum(game["won"] for game in history)
    draws = sum(game["drew"] for game in history)
    losses = total - wins - draws
    observed_score = prate(history)

    rated_games = []
    for game in history:
        try:
            player_rating = int(game.get("player_rating") or 0)
            opponent_rating = int(game.get("opp_rating") or 0)
        except (TypeError, ValueError):
            continue
        if player_rating > 0 and opponent_rating > 0:
            rated_games.append((player_rating, opponent_rating))

    latest_rating = next((player for player, _ in reversed(rated_games)), 0)
    if len(rated_games) >= 5 and latest_rating:
        rating_baseline = sum(
            expected_score(latest_rating, opponent)
            for _, opponent in rated_games
        ) / len(rated_games)
        model_basis = "recent results and ratings against a similar opponent pool"
    else:
        rating_baseline = 0.5
        model_basis = "recent results; rating data was limited"

    # Treat ten rating-baseline games as a conservative prior, then let the
    # player's recent form increasingly influence the estimate as n grows.
    prior_games = 10
    expected_points = (
        observed_score * total + rating_baseline * prior_games
    ) / (total + prior_games)

    # Elo estimates points, not wins. Estimate draws from the player's own
    # history, then split expected points into win/draw/loss probabilities.
    draw_probability = (draws + 0.5) / (total + 1)
    draw_probability = min(
        draw_probability,
        2 * min(expected_points, 1 - expected_points),
    )
    probabilities = [
        max(0.0, expected_points - draw_probability / 2),
        draw_probability,
        max(0.0, 1 - expected_points - draw_probability / 2),
    ]
    probability_total = sum(probabilities)
    probabilities = [probability / probability_total for probability in probabilities]

    return {
        "games": total,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "observed_score": observed_score,
        "rating_baseline": rating_baseline,
        "basis": model_basis,
        "probabilities": allocate_counts(probabilities, 100),
        "projection": allocate_counts(probabilities, horizon),
        "horizon": horizon,
        "rating_games": len(rated_games),
    }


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


def play_recommendation(games: list[dict], now: datetime) -> dict:
    history = games[-20:]
    total = len(history)
    if total < 5:
        return {
            "action": "play",
            "headline": "Let’s get a few games on the board.",
            "advice": f"I found {total} recent game{'s' if total != 1 else ''}. Play a few more in this time control; then I can make a personal forecast instead of guessing.",
        }

    last_three = history[-3:]
    recent_streak = (
        len(last_three) == 3
        and now.timestamp() - last_three[0]["end_time"] <= 6 * 60 * 60
    )
    if recent_streak and all(game["lost"] for game in last_three):
        return {
            "action": "wait",
            "headline": "Pause the queue for 15 minutes.",
            "advice": "Three losses in a row is a good moment to reset, not chase points. Get away from the screen, then decide if you still want another game.",
        }

    if total >= 20:
        earlier_ten, recent_ten = history[-20:-10], history[-10:]
        earlier_score, recent_score = prate(earlier_ten), prate(recent_ten)
        change = recent_score - earlier_score
        if change <= -0.18:
            return {
                "action": "wait",
                "headline": "Call it for now.",
                "advice": f"Your last 10 scored {recent_score:.0%}, down {abs(change):.0%} from the 10 before. Take a proper break; the next queue can wait.",
            }
        if change >= 0.18:
            return {
                "action": "play",
                "headline": "Your form is warming up.",
                "advice": f"Your last 10 scored {recent_score:.0%}, up {change:.0%} from the 10 before. Play a three-game set, then stop and keep the session tidy.",
            }

    recent_ten = history[-10:]
    recent_score = prate(recent_ten)
    recent_wins = sum(game["won"] for game in recent_ten)
    recent_draws = sum(game["drew"] for game in recent_ten)
    if recent_score <= 0.35:
        return {
            "action": "wait",
            "headline": "Give your focus a breather.",
            "advice": f"Your last {len(recent_ten)} scored {recent_score:.0%} ({recent_wins} wins, {recent_draws} draws). Leave the next game for later and come back fresh.",
        }
    if recent_score >= 0.6:
        return {
            "action": "play",
            "headline": "Good time for a short set.",
            "advice": f"You scored {recent_score:.0%} in your last {len(recent_ten)}. Play up to three games, then take a break before the good form turns into autopilot.",
        }

    return {
        "action": "play",
        "headline": "Play one focused set.",
        "advice": f"Your last {len(recent_ten)} were mixed: {recent_wins} wins, {recent_draws} draws, and {len(recent_ten) - recent_wins - recent_draws} losses. Queue for two games, then check in with your focus.",
    }


# Main app
header_brand, header_theme = st.columns([3, 2])
with header_brand:
    st.markdown('<div class="brandmark"><span class="brand-glyph">♞</span><span>Chess weather</span></div>', unsafe_allow_html=True)
with header_theme:
    st.toggle("Light / dark", key="light_mode")

hero_slot = st.empty()
with st.form("player_search", clear_on_submit=False):
    st.markdown('<div class="search-intro">Who is stepping up?</div><div class="search-hint">Add a Chess.com name or profile link, then choose a time control.</div>', unsafe_allow_html=True)
    input_col, button_col = st.columns([3, 2], vertical_alignment="bottom")
    with input_col:
        username_input = st.text_input(
            "Chess.com username",
            placeholder="♞  Username or profile link",
            label_visibility="collapsed",
            key="player_input",
        )
    with button_col:
        search = st.form_submit_button(
            "🔮 Shake the ball",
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
forecast = None
best_window = None
recent_games = []
page_error = st.session_state.get("player_query_error")
loading_slot = st.empty()
forecast_slot = st.empty()

if username and not page_error:
    try:
        tz_label = st.context.timezone
    except (AttributeError, RuntimeError):
        tz_label = None
    tz_label = tz_label or "UTC"
    player_tz = get_tz(tz_label)
    loading_slot.markdown(
        '<div class="loading-row"><span class="loading-orb" aria-hidden="true">♞</span>'
        '<div><div class="loading-title">Shaking the crystal ball...</div>'
        f'<div class="loading-copy">Reading your recent {time_class} games and rating field</div></div></div>',
        unsafe_allow_html=True,
    )

    status = check_player(username)
    if status == 404:
        page_error = f"Could not find {username} on Chess.com. Check the spelling and try again."
    elif status != 200:
        page_error = "Chess.com is not answering right now. Try again in a little while."
    else:
        raw_games = fetch_recent_games(username, time_class)
        if not raw_games:
            page_error = f"No {time_class} games found for {username}. Try a different time control."
        else:
            games = get_games(raw_games, username, time_class, tz_label, rated_only=False)
            recent_games = games[-20:]
            if not recent_games:
                page_error = f"No usable {time_class} games found for {username}. Try a different time control."
            else:
                recommendation = play_recommendation(
                    recent_games, datetime.now(player_tz)
                )
                forecast = build_forecast(recent_games)
                best_window = best_time(recent_games)
    loading_slot.empty()

if recommendation:
    headline = recommendation["headline"]
    copy = recommendation["advice"]
    kicker = f"Today’s call for @{_html.escape(username)}"
    best_time_html = (
        f'<div class="forecast-note"><strong>Your sharpest window:</strong> '
        f'{block_label(best_window["hour"])} local time, from {best_window["games"]} games.</div>'
        if best_window else ""
    )
    basis_html = f'<div class="sample-note">Based on the last {len(recent_games)} {time_class} games.</div>'
else:
    headline = "What’s the chess forecast?"
    copy = "Search any Chess.com player. I’ll check their latest games, then turn the pattern into a simple play-or-pause call."
    kicker = "A little luck, with receipts"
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
    f'<span class="board-note">a little knight, lots of possibilities</span>'
    f'</div></div>',
    unsafe_allow_html=True,
)

if forecast:
    projected_wins, projected_draws, projected_losses = forecast["projection"]
    win_pct, draw_pct, loss_pct = forecast["probabilities"]
    probabilities_html = "".join(
        f'<div class="probability"><div class="probability-label">'
        f'<span>{label} chance</span><strong>{probability}%</strong></div>'
        f'<div class="prob-track"><div class="prob-fill" style="width:{probability}%"></div></div></div>'
        for label, probability in (
            ("Win", win_pct), ("Draw", draw_pct), ("Loss", loss_pct)
        )
    )
    caveat = (
        f"Estimate uses {forecast['games']} recent {time_class} games and "
        f"{forecast['basis']}. Assumes the next opponents are similar; it is not a promise."
    )
    forecast_html = (
        '<div class="forecast-card">'
        '<div class="forecast-heading">If your next five look like these</div>'
        f'<div class="forecast-subhead">A personal estimate from your recent game mix</div>'
        '<div class="forecast-counts">'
        f'<div class="forecast-count"><strong>{projected_wins}</strong><span>wins</span></div>'
        f'<div class="forecast-count"><strong>{projected_draws}</strong><span>draws</span></div>'
        f'<div class="forecast-count"><strong>{projected_losses}</strong><span>losses</span></div>'
        '</div>'
        f'<div class="probability-grid">{probabilities_html}</div>'
        f'<p class="forecast-caveat">{_html.escape(caveat)}</p>'
        '</div>'
    )
    forecast_slot.markdown(forecast_html, unsafe_allow_html=True)

if page_error:
    if st.session_state.get("player_query_error"):
        st.warning(page_error)
    else:
        st.info(page_error)
elif username and len(recent_games) < 5:
    st.info(f"Only {len(recent_games)} recent games found. Play a few more in this time control to unlock a useful forecast.")
