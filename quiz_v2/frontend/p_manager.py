"""PAGE: Question Manager (Pink theme) - add your own questions"""
import streamlit as st

from backend import database as db
from backend.quiz_engine import LEVELS, add_question, load_questions
from frontend import theme as T


def render():
    T.inject("manager")
    T.hero("Question Manager", "Add your own questions - the quiz updates automatically!", "manager")
    with st.form("add_q", clear_on_submit=True):
        c1, c2 = st.columns(2)
        cat = c1.selectbox("Category", db.CATEGORIES)
        new_cat = c1.text_input("Or type a new category name (optional)")
        diff = c2.selectbox("Difficulty", LEVELS)
        text = st.text_area("Question")
        o1, o2 = st.columns(2)
        opts = [o1.text_input("Option A"), o2.text_input("Option B"),
                o1.text_input("Option C"), o2.text_input("Option D")]
        correct = st.radio("Correct answer", ["A", "B", "C", "D"], horizontal=True)
        expl = st.text_input("Explanation (why the answer is correct)")
        if st.form_submit_button("➕ Add Question"):
            ok, msg = add_question(new_cat or cat, diff, text, opts, "ABCD".index(correct), expl)
            (st.success if ok else st.error)(msg)
    q = load_questions()
    st.subheader(f"📚 Question Bank ({len(q)} questions)")
    pick = st.multiselect("Category filter", sorted(q["category"].unique()))
    view = q[q["category"].isin(pick)] if pick else q
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download question bank CSV", q.to_csv(index=False), "questions.csv", "text/csv")
