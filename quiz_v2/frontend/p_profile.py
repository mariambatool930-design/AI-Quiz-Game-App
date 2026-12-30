"""PAGE: My Profile (Violet/Pink theme) - rank, XP, achievements, history"""
import streamlit as st

from backend import database as db
from backend.quiz_engine import ACHIEVEMENTS, rank_info
from frontend import theme as T

ss = st.session_state


def render():
    T.inject("profile")
    T.hero(f"{ss.avatar} {ss.user}", "Your rank, XP and achievements", "profile")
    stats = db.get_player_stats(ss.user)
    r = rank_info(stats["xp"])
    nxt = f"{r['next'] - stats['xp']} XP to go" if r["next"] else "Max rank! 🎉"
    st.markdown(T.clean(f'<div class="scard"><div class="lbl">Current Rank</div>'
                        f'<div class="val">{r["icon"]} {r["name"]}</div><br>' + T.xp_bar(r["pct"]) +
                        f'<small style="color:#64748b">{stats["xp"]} XP • Next rank: {nxt}</small></div>'),
                unsafe_allow_html=True)
    st.write("")
    T.stat_row([("Games", stats["games"], "🎮", "#8b5cf6"), ("Avg Accuracy", f"{stats['accuracy']:.0f}%", "🎯", "#ec4899"),
                ("Best Score", stats["best"], "🏅", "#f59e0b"), ("Best Streak", stats["max_streak"], "🔥", "#f97316")])
    daily = "✅ Completed" if db.daily_done(ss.user) else "⏳ Not played yet"
    st.info(f"📅 Today's Daily Challenge: **{daily}**")
    st.subheader("🏅 Achievements")
    got = db.get_achievements(ss.user)
    cols = st.columns(4)
    for i, (name, desc) in enumerate(ACHIEVEMENTS.items()):
        cls = "ach" if name in got else "ach locked"
        when = f"<small>🗓️ {got[name][:10]}</small>" if name in got else "<small>🔒 Locked</small>"
        cols[i % 4].markdown(T.clean(f'<div class="{cls}"><b>{T.esc(name)}</b><small>{T.esc(desc)}</small>{when}</div>'),
                             unsafe_allow_html=True)
    st.subheader("🕒 Recent Games")
    s = db.get_sessions(ss.user)
    if s.empty:
        st.caption("No games played yet.")
    else:
        view = s.sort_values("played_at", ascending=False).head(10)[
            ["played_at", "mode", "category", "score", "accuracy", "max_streak"]]
        view.columns = ["Played at", "Mode", "Category", "Score", "Accuracy %", "Best streak"]
        st.dataframe(view, use_container_width=True, hide_index=True)
