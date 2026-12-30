"""FRONTEND - A different colour theme for every page + reusable UI components."""
import html as _h

import streamlit as st

THEMES = {  # page: (color1, color2, icon)
    "login": ("#4f46e5", "#06b6d4", "🧠"),
    "play": ("#6366f1", "#a855f7", "🎮"),
    "dashboard": ("#0ea5e9", "#14b8a6", "📊"),
    "leaderboard": ("#f59e0b", "#ef4444", "🏆"),
    "profile": ("#8b5cf6", "#ec4899", "👤"),
    "eda": ("#16a34a", "#0d9488", "🔬"),
    "manager": ("#ec4899", "#f43f5e", "🧰"),
    "about": ("#334155", "#6366f1", "ℹ️"),
}
NAV = ["🎮 Play", "📊 Dashboard", "🏆 Leaderboard", "👤 My Profile", "🔬 EDA Lab", "🧰 Question Manager", "ℹ️ About"]
NAV_DASH = NAV[1]


def clean(h):
    """Stops Markdown from treating indented HTML as a code block."""
    return "".join(line.strip() for line in h.splitlines())


def esc(x):
    return _h.escape(str(x))


def inject(key):
    c1, c2, _ = THEMES[key]
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
html, body, .stApp, [class*="css"] {{ font-family: 'Poppins', sans-serif; }}
.stApp {{ background: linear-gradient(180deg, {c1}14 0%, transparent 45%); }}
@keyframes slideIn {{ from {{opacity:0; transform:translateY(-14px);}} to {{opacity:1; transform:none;}} }}
@keyframes fadeIn {{ from {{opacity:0;}} to {{opacity:1;}} }}
@keyframes floaty {{ 0%,100% {{transform:translateY(0);}} 50% {{transform:translateY(-7px);}} }}
@keyframes pulse {{ 0%,100% {{transform:scale(1);}} 50% {{transform:scale(1.06);}} }}
.hero {{ display:flex; align-items:center; gap:18px; padding:22px 28px; border-radius:22px; color:#fff;
  background:linear-gradient(135deg,{c1},{c2}); box-shadow:0 12px 32px {c1}66; margin-bottom:20px; animation:slideIn .6s ease; }}
.hero h1 {{ margin:0; padding:0; font-size:1.9rem; color:#fff; }}
.hero p {{ margin:4px 0 0; color:#fff; opacity:.92; }}
.hero-icon {{ font-size:2.8rem; animation:floaty 3s ease-in-out infinite; }}
.scard {{ background:#fff; border-radius:16px; padding:14px 16px; border-left:6px solid {c1};
  box-shadow:0 4px 14px #0000001a; transition:transform .2s, box-shadow .2s; animation:fadeIn .5s; }}
.scard:hover {{ transform:translateY(-4px); box-shadow:0 12px 24px #00000026; }}
.scard .lbl {{ font-size:.72rem; color:#64748b; text-transform:uppercase; letter-spacing:.06em; }}
.scard .val {{ font-size:1.45rem; font-weight:700; color:#0f172a; }}
.qcard {{ padding:22px 24px; border-radius:20px; background:#fff; border:2px solid {c1}; color:#1e1b4b;
  box-shadow:0 10px 28px {c1}33; font-size:1.25rem; font-weight:600; margin:12px 0; animation:fadeIn .4s; }}
.chip {{ display:inline-block; padding:3px 12px; border-radius:999px; font-size:.72rem; font-weight:600; color:#fff; margin-right:6px; }}
.fb {{ padding:18px 22px; border-radius:18px; color:#fff; font-size:1.2rem; font-weight:700; animation:slideIn .4s; }}
.fb-ok {{ background:linear-gradient(135deg,#16a34a,#22c55e); box-shadow:0 8px 22px #16a34a55; }}
.fb-bad {{ background:linear-gradient(135deg,#dc2626,#f97316); box-shadow:0 8px 22px #dc262655; }}
.expl {{ background:#f8fafc; border-left:5px solid {c1}; color:#334155; padding:14px 18px; border-radius:12px; margin-top:12px; }}
.timer {{ font-size:2rem; font-weight:700; text-align:center; color:{c1}; }}
.timer.low {{ color:#ef4444; animation:pulse .6s infinite; }}
.grade {{ font-size:4rem; font-weight:800; text-align:center; background:linear-gradient(135deg,{c1},{c2});
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; animation:pulse 2s infinite; }}
.xpbar {{ background:#e2e8f0; border-radius:999px; height:12px; overflow:hidden; }}
.xpfill {{ height:100%; background:linear-gradient(90deg,{c1},{c2}); border-radius:999px; }}
.podium {{ display:flex; justify-content:center; align-items:flex-end; gap:14px; margin:18px 0 26px; }}
.pod {{ text-align:center; border-radius:18px 18px 0 0; padding:12px 8px; width:160px; color:#fff; font-weight:700; animation:slideIn .7s; }}
.ach {{ background:#fff; border-radius:16px; padding:14px 10px; text-align:center; color:#1e293b;
  box-shadow:0 4px 14px #0000001a; margin-bottom:12px; min-height:112px; }}
.ach.locked {{ filter:grayscale(1); opacity:.4; }}
.ach b {{ font-size:1rem; }} .ach small {{ color:#64748b; display:block; margin-top:4px; }}
.pcard {{ background:#ffffff14; border-radius:16px; padding:14px; text-align:center; }}
div.stButton > button, div.stDownloadButton > button, div[data-testid="stFormSubmitButton"] > button {{
  background:linear-gradient(135deg,{c1},{c2}); color:#fff; border:none; border-radius:12px;
  padding:.55rem 1.3rem; font-weight:600; transition:transform .15s, box-shadow .15s; }}
div.stButton > button:hover, div.stDownloadButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {{
  transform:translateY(-2px); box-shadow:0 8px 18px {c1}66; color:#fff; border:none; }}
div.stButton > button:disabled {{ opacity:.45; }}
[data-testid="stSidebar"] {{ background:linear-gradient(180deg,#0f172a,#1e1b4b); }}
[data-testid="stSidebar"] * {{ color:#e2e8f0; }}
[data-baseweb="tab-list"] {{ gap:6px; }}
[data-baseweb="tab"] {{ border-radius:10px 10px 0 0; font-weight:600; }}
</style>""", unsafe_allow_html=True)


def hero(title, subtitle, key):
    icon = THEMES[key][2]
    st.markdown(clean(f'<div class="hero"><div class="hero-icon">{icon}</div>'
                      f'<div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div></div>'), unsafe_allow_html=True)


def card_html(label, value, icon="", color=None):
    style = f' style="border-left-color:{color}"' if color else ""
    return (f'<div class="scard"{style}><div class="lbl">{icon} {esc(label)}</div>'
            f'<div class="val">{esc(value)}</div></div>')


def stat_row(items):
    """items = [(label, value, icon, color), ...]"""
    cols = st.columns(len(items))
    for col, it in zip(cols, items):
        label, value = it[0], it[1]
        icon = it[2] if len(it) > 2 else ""
        color = it[3] if len(it) > 3 else None
        col.markdown(clean(card_html(label, value, icon, color)), unsafe_allow_html=True)


def chip(text, color):
    return f'<span class="chip" style="background:{color}">{esc(text)}</span>'


DIFF_COLOR = {"Easy": "#22c55e", "Medium": "#f59e0b", "Hard": "#ef4444"}


def xp_bar(pct):
    return f'<div class="xpbar"><div class="xpfill" style="width:{max(2, min(pct, 100))}%"></div></div>'


def podium(df):
    height = {0: 170, 1: 130, 2: 100}
    color = {0: "#f59e0b", 1: "#94a3b8", 2: "#b45309"}
    medal = {0: "🥇", 1: "🥈", 2: "🥉"}
    parts = []
    for pos in (1, 0, 2):
        if pos < len(df):
            r = df.iloc[pos]
            parts.append(f'<div class="pod" style="height:{height[pos]}px;background:linear-gradient(180deg,{color[pos]},{color[pos]}bb)">'
                         f'<div style="font-size:2rem">{medal[pos]}</div><div>{esc(r["Player"])}</div>'
                         f'<div style="font-size:.85rem">{int(r["Best Score"])} pts</div></div>')
    st.markdown(clean(f'<div class="podium">{"".join(parts)}</div>'), unsafe_allow_html=True)
