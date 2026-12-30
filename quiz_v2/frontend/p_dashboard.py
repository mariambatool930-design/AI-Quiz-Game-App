"""PAGE: Analytics Dashboard (Blue/Teal theme)"""
import matplotlib.pyplot as plt
import streamlit as st

from backend import analytics as an
from backend import database as db
from backend.quiz_engine import ai_feedback, recommend_category
from frontend import theme as T

ss = st.session_state


def show(fig):
    if fig is None:
        st.info("The radar chart needs data from at least 3 categories.")
        return
    st.pyplot(fig)
    plt.close(fig)


def render():
    T.inject("dashboard")
    T.hero("Analytics Dashboard", "A complete analysis of your performance with Matplotlib + Seaborn", "dashboard")
    all_s = db.get_sessions()
    if all_s.empty:
        st.info("No data yet. Play a quiz or add demo data from Admin Tools in the sidebar.")
        return
    players = ["Everyone"] + sorted(all_s["player"].unique().tolist())
    who = st.selectbox("👤 Select player", players, index=players.index(ss.user) if ss.user in players else 0)
    df, sess = db.get_answers(who), db.get_sessions(who)
    if df.empty:
        st.warning("This player has no data yet.")
        return
    T.stat_row([("Accuracy", f"{df['correct'].mean() * 100:.0f}%", "🎯", "#0ea5e9"),
                ("Avg Time", f"{df['time_taken'].mean():.1f}s", "⏱️", "#14b8a6"),
                ("Games", len(sess), "🎮", "#6366f1"),
                ("Best Score", int(sess["score"].max()), "🏅", "#f59e0b"),
                ("Best Streak", int(sess["max_streak"].max()), "🔥", "#f97316")])
    st.write("")
    t1, t2, t3, t4 = st.tabs(["📈 Overview", "⏱️ Speed Analysis", "📅 Progress & Prediction", "🤖 AI Insights"])
    with t1:
        a, b = st.columns(2)
        with a:
            show(an.accuracy_by_category(df, "crest"))
            show(an.radar_skills(df, "#14b8a6"))
        with b:
            show(an.accuracy_by_difficulty(df))
            show(an.mode_donut(sess, "GnBu"))
    with t2:
        a, b = st.columns(2)
        with a:
            show(an.time_distribution(df, ("#14b8a6", "#f43f5e")))
        with b:
            show(an.time_box_by_difficulty(df))
        show(an.correlation_heatmap(df, "GnBu"))
        st.caption("Heatmap: +1 means two values rise together, -1 means they move in opposite directions.")
    with t3:
        show(an.progress_over_time(sess, "#0ea5e9"))
        pred, slope = an.predict_next_accuracy(sess)
        if pred is None:
            st.info("At least 3 games are needed for a prediction.")
        else:
            trend = "📈 Improving" if slope > 0.5 else "📉 Declining" if slope < -0.5 else "➡️ Stable"
            T.stat_row([("AI Predicted Next Accuracy", f"{pred:.0f}%", "🔮", "#8b5cf6"),
                        ("Trend", trend, "", "#14b8a6"), ("Slope", f"{slope:+.2f} / game", "", "#0ea5e9")])
        a, b = st.columns(2)
        with a:
            show(an.score_distribution(sess, "#0ea5e9"))
        with b:
            show(an.activity_by_day(sess, "#14b8a6"))
    with t4:
        for m in ai_feedback(df):
            st.markdown(T.clean(f'<div class="expl">{T.esc(m)}</div>'), unsafe_allow_html=True)
        weak = recommend_category(df)
        if weak:
            st.success(f"🎯 Recommendation: play your next game in the **{weak}** category.")
        show(an.category_difficulty_heatmap(df, "YlGnBu"))
        st.download_button("⬇️ Download data CSV", df.to_csv(index=False), "quiz_answers.csv", "text/csv")
