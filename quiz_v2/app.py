"""AI Smart Quiz Arena - ENTRY POINT.   Run:  python -m streamlit run app.py"""
import streamlit as st

from backend import database as db
from backend.quiz_engine import rank_info
from frontend import p_about, p_dashboard, p_eda, p_leaderboard, p_login, p_manager, p_play, p_profile
from frontend import theme as T

st.set_page_config(page_title="AI Smart Quiz Arena", page_icon="🧠", layout="wide")
db.init_db()
ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("avatar", "🙂")

if ss.user is None:
    p_login.render()
    st.stop()

ROUTES = {T.NAV[0]: p_play.render, T.NAV[1]: p_dashboard.render, T.NAV[2]: p_leaderboard.render,
          T.NAV[3]: p_profile.render, T.NAV[4]: p_eda.render, T.NAV[5]: p_manager.render,
          T.NAV[6]: p_about.render}

with st.sidebar:
    stats = db.get_player_stats(ss.user)
    r = rank_info(stats["xp"])
    st.markdown(T.clean(
        f'<div class="pcard"><div style="font-size:2.4rem">{ss.avatar}</div><b>{T.esc(ss.user)}</b><br>'
        f'{r["icon"]} {r["name"]} • {stats["xp"]} XP' + T.xp_bar(r["pct"]) + '</div>'), unsafe_allow_html=True)
    st.write("")
    page = st.radio("Navigation", T.NAV, key="nav", label_visibility="collapsed")
    st.divider()
    if st.button("🚪 Logout", use_container_width=True):
        ss.clear()
        st.rerun()
    with st.expander("🛠️ Admin Tools"):
        if st.button("➕ Add demo data", use_container_width=True):
            db.seed_demo_data()
            st.success("Demo data added!")
        if st.button("🗑️ Delete all game data", use_container_width=True):
            db.clear_data()
            st.warning("All game data deleted.")

ROUTES[page]()
