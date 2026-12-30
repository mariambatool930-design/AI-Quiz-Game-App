"""PAGE: EDA Lab (Green theme) - Exploratory Data Analysis step by step"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from backend import analytics as an
from backend import database as db
from backend.quiz_engine import load_questions
from frontend import theme as T


def show(fig):
    st.pyplot(fig)
    plt.close(fig)


def render():
    T.inject("eda")
    T.hero("EDA Lab", "Exploratory Data Analysis in 5 easy steps", "eda")
    q = load_questions()
    T.stat_row([("Rows", q.shape[0], "📄", "#16a34a"), ("Columns", q.shape[1], "🧱", "#0d9488"),
                ("Categories", q["category"].nunique(), "📚", "#22c55e"),
                ("Missing values", int(q.isna().sum().sum()), "🧹", "#f59e0b")])
    st.write("")
    t1, t2, t3, t4, t5 = st.tabs(["1️⃣ Load", "2️⃣ Clean", "3️⃣ Describe", "4️⃣ Visualize", "5️⃣ Insights"])
    with t1:
        st.code("df = pd.read_csv('data/questions.csv')\ndf.head()", language="python")
        st.dataframe(q.head(10), use_container_width=True, hide_index=True)
    with t2:
        st.code("df.isna().sum()\ndf.duplicated().sum()\ndf.dtypes", language="python")
        info = pd.DataFrame({"Column": q.columns, "Type": q.dtypes.astype(str).values,
                             "Nulls": q.isna().sum().values, "Unique": q.nunique().values})
        st.dataframe(info, use_container_width=True, hide_index=True)
        dup = int(q.duplicated(subset="question").sum())
        (st.success if dup == 0 and q.isna().sum().sum() == 0 else st.warning)(
            f"Duplicate questions: {dup} | Missing values: {int(q.isna().sum().sum())}")
    with t3:
        st.code("pd.crosstab(df.category, df.difficulty)\ndf.question.str.len().describe()", language="python")
        a, b = st.columns(2)
        a.write("**Category x Difficulty**")
        a.dataframe(pd.crosstab(q["category"], q["difficulty"]), use_container_width=True)
        b.write("**Question length statistics**")
        b.dataframe(q["question"].str.len().describe().round(1).to_frame("characters"), use_container_width=True)
    with t4:
        st.code("sns.countplot(data=df, x='category', hue='difficulty')", language="python")
        a, b = st.columns(2)
        with a:
            show(an.questions_eda(q))
        with b:
            show(an.question_length_hist(q))
        ans = db.get_answers()
        if not ans.empty:
            st.write("**EDA on player data**")
            a, b = st.columns(2)
            with a:
                show(an.correlation_heatmap(ans, "Greens"))
            with b:
                show(an.time_distribution(ans, ("#16a34a", "#f97316")))
    with t5:
        ct = pd.crosstab(q["category"], q["difficulty"])
        longest = q.loc[q["question"].str.len().idxmax()]
        st.markdown(f"- 📚 Category with the most questions: **{q['category'].value_counts().idxmax()}**\n"
                    f"- ⚖️ Question bank is {'balanced' if ct.nunique().max() == 1 else 'unbalanced'} "
                    f"(same number of questions in every category/difficulty).\n"
                    f"- 📏 Longest question ({len(longest['question'])} chars): *{longest['question']}*")
        ans = db.get_answers()
        if not ans.empty:
            hardest = ans.groupby("category")["correct"].mean().idxmin()
            st.markdown(f"- 🎯 Hardest category for players: **{hardest}**")
