"""PAGE: About (Slate/Indigo theme) - teacher presentation helper"""
import streamlit as st

from frontend import theme as T


def render():
    T.inject("about")
    T.hero("About Project", "Architecture, AI logic and technologies at a glance", "about")
    st.subheader("🏗️ Architecture")
    st.graphviz_chart("""digraph {
      rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#e0e7ff", fontname="Helvetica"];
      User -> Frontend [label="clicks"];
      Frontend [label="Frontend\\n(Streamlit pages)"];
      Frontend -> Engine [label="answers"];
      Engine [label="Quiz Engine\\n(Adaptive AI)"];
      Engine -> DB [label="save"];
      DB [label="SQLite DB", fillcolor="#fde68a"];
      CSV [label="questions.csv", fillcolor="#fde68a"]; CSV -> Engine;
      DB -> Analytics [label="read"];
      Analytics [label="Analytics\\n(pandas + seaborn)", fillcolor="#bbf7d0"];
      Analytics -> Frontend [label="charts"];
    }""")
    with st.expander("🤖 Where is AI used?", expanded=True):
        st.markdown("""
- **Adaptive difficulty:** 2 correct answers → level UP, 2 wrong → level DOWN
- **Smart scoring:** base points + speed bonus + streak bonus × mode multiplier
- **AI feedback:** detects your strongest and weakest category
- **AI prediction:** numpy `polyfit` (linear regression) predicts your next game accuracy
- **Recommendation:** suggests practising your weakest category""")
    with st.expander("✨ Features"):
        st.markdown("""
Login/Register (hashed passwords) • 4 game modes • Live timer on every question (timeout = wrong) • 50-50 + Skip lifelines •
Explanations • XP & 6 ranks • 8 achievements • Daily Challenge • Leaderboard podium •
Dashboard (12 charts) • EDA Lab • Question Manager • CSV downloads""")
    with st.expander("🛠️ Technologies"):
        st.markdown("**Python, Streamlit, SQLite, Pandas, NumPy, Matplotlib, Seaborn**")
    with st.expander("🎤 Presentation tips"):
        st.markdown("""
1. Explain the problem first, then give a live demo (one Blitz game)
2. Explain each dashboard chart in one line
3. Walk through the 5 steps of the EDA Lab
4. Finish by adding a new question in the Question Manager""")
