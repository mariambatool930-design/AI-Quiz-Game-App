"""PAGE: Leaderboard (Gold/Red theme) - podium + filters"""
import streamlit as st

from backend import database as db
from frontend import theme as T

ss = st.session_state


def render():
    T.inject("leaderboard")
    T.hero("Hall of Fame", "Top players compete here - can you reach the podium?", "leaderboard")
    c1, c2 = st.columns(2)
    mode = c1.selectbox("🎯 Mode", ["All"] + db.MODE_NAMES)
    cat = c2.selectbox("📚 Category", ["All"] + db.CATEGORIES)
    lb = db.get_leaderboard(mode, cat, 20)
    if lb.empty:
        st.info("No scores for this filter yet.")
        return
    T.podium(lb)
    lb.insert(0, "Rank", range(1, len(lb) + 1))
    st.dataframe(lb, use_container_width=True, hide_index=True,
                 column_config={"Avg Accuracy %": st.column_config.ProgressColumn(
                     "Avg Accuracy %", min_value=0, max_value=100, format="%.0f%%"),
                     "Best Score": st.column_config.NumberColumn("Best Score", format="%d ⭐")})
    mine = lb[lb["Player"] == ss.user]
    if not mine.empty:
        st.success(f"📍 Your rank: **#{int(mine.iloc[0]['Rank'])}** (Best score {int(mine.iloc[0]['Best Score'])})")
    else:
        st.info("You are not on this list yet. Play a game!")
