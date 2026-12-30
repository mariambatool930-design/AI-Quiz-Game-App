"""PAGE: Play (Indigo/Purple theme) - 4 modes, per-question timer, lifelines, explanations, results."""
import random
import time

import pandas as pd
import streamlit as st

from backend import database as db
from backend.quiz_engine import (MODES, QUOTES, QuizEngine, ai_feedback, check_achievements,
                                 rank_info, rules_text)
from frontend import theme as T

ss = st.session_state
KEYS = ["engine", "q", "hidden", "lifeline", "t0", "last", "result", "game_cat", "quote"]


def reset():
    for k in KEYS:
        ss.pop(k, None)
    ss.stage = "setup"


def render():
    T.inject("play")
    ss.setdefault("stage", "setup")
    {"setup": setup, "question": question, "feedback": feedback, "result": result}[ss.stage]()


# ------------------------------------------------------------ SETUP
def setup():
    T.hero("Quiz Arena", "Pick a mode, beat the clock and climb the ranks!", "play")
    user = ss.user
    stats = db.get_player_stats(user)
    r = rank_info(stats["xp"])
    T.stat_row([("Rank", f"{r['icon']} {r['name']}", "", "#6366f1"), ("Total XP", stats["xp"], "⭐", "#a855f7"),
                ("Games", stats["games"], "🎮", "#ec4899"), ("Best Score", stats["best"], "🏅", "#f59e0b")])
    st.write("")
    mode = st.radio("🎯 Choose a game mode", list(MODES), horizontal=True,
                    format_func=lambda m: f"{MODES[m]['icon']} {m}")
    st.info(f"{MODES[mode]['icon']} {MODES[mode]['desc']}")
    cat, num = "All", 5
    c1, c2 = st.columns(2)
    if mode != "Daily Challenge":
        cat = c1.selectbox("📚 Category", ["All"] + db.CATEGORIES)
        max_q = 12 if cat != "All" else 15
        if mode == "Survival":
            num = 20
            c2.write("♾️ Survival: up to 20 questions or until you lose all lives")
        else:
            num = c2.slider("🔢 Number of questions", 5, max_q, min(10, max_q))
    total = 5 if mode == "Daily Challenge" else num
    st.markdown("#### 📋 Game rules")
    for line in rules_text(mode, total):
        st.markdown(f"- {line}")
    done = mode == "Daily Challenge" and db.daily_done(user)
    if done:
        st.warning("📅 You have already completed today's Daily Challenge. Come back tomorrow!")
    ss.setdefault("quote", random.choice(QUOTES))
    st.caption(f"💬 {ss.quote}")
    if st.button("🚀 Start Game", disabled=done):
        ss.engine = QuizEngine(cat, num, mode)
        ss.game_cat, ss.lifeline = cat, False
        ss.q = ss.engine.next_question()
        ss.hidden, ss.t0 = [], time.time()
        ss.stage = "question"
        st.rerun()


# ------------------------------------------------------------ QUESTION
def record(choice):
    e, q = ss.engine, ss.q
    secs = time.time() - ss.t0
    ok, pts = e.submit(q, choice, secs)
    ss.last = {"ok": ok, "pts": pts, "secs": secs, "timeout": choice is None}
    ss.stage = "feedback"


@st.fragment(run_every=1)
def timer_box():
    """Live countdown. When it reaches zero the question is marked WRONG automatically."""
    if ss.get("stage") != "question":
        return
    limit = ss.engine.time_limit
    left = limit - (time.time() - ss.t0)
    if left <= 0:
        record(None)
        st.rerun(scope="app")
        return
    cls = "timer low" if left <= 5 else "timer"
    st.markdown(f'<div class="{cls}">⏱️ {int(left) + 1}s</div>', unsafe_allow_html=True)
    st.progress(max(left, 0) / limit)


def question():
    e, q = ss.engine, ss.q
    n = len(e.history)
    if e.lives is not None:
        lives = f"{'❤️' * e.lives}{'🖤' * (3 - e.lives)}"
        T.stat_row([("Score", e.score, "⭐", "#6366f1"), ("AI Level", e.level_name, "🤖", "#a855f7"),
                    ("Streak", f"{e.streak} 🔥", "", "#f97316"), ("Lives", lives, "", "#ec4899")])
    else:
        T.stat_row([("Score", e.score, "⭐", "#6366f1"), ("AI Level", e.level_name, "🤖", "#a855f7"),
                    ("Streak", f"{e.streak} 🔥", "", "#f97316"), ("Question", f"{n + 1} / {e.total}", "", "#ec4899")])
    st.write("")
    st.progress(min(n / e.total, 1.0), text=f"Question {n + 1} of {e.total} - the game ends after {e.total} questions")
    timer_box()
    chips = T.chip(q["category"], "#6366f1") + T.chip(q["difficulty"], T.DIFF_COLOR[q["difficulty"]])
    st.markdown(T.clean(f'<div class="qcard">{chips}<br>{T.esc(q["question"])}</div>'), unsafe_allow_html=True)
    options = [o for o in q["options"] if o not in ss.hidden]
    choice = st.radio("Answer", options, index=None, key=f"opt_{n}_{q['id']}", label_visibility="collapsed")
    b1, b2, b3 = st.columns(3)
    if b1.button("✅ Submit", use_container_width=True):
        if choice is None:
            st.warning("Please choose an option first.")
        else:
            record(choice)
            st.rerun()
    if b2.button("🎯 50-50", use_container_width=True, disabled=ss.lifeline or len(options) <= 2):
        ss.hidden = random.sample([o for o in q["options"] if o != q["answer"]], 2)
        ss.lifeline = True
        st.rerun()
    if b3.button(f"⏭️ Skip ({e.skips_left})", use_container_width=True, disabled=e.skips_left <= 0):
        nq = e.next_question()
        if nq:
            e.skips_left -= 1
            ss.q, ss.hidden, ss.t0 = nq, [], time.time()
            st.rerun()
        else:
            st.warning("No questions left to skip to.")


# ------------------------------------------------------------ FEEDBACK
def feedback():
    e, q, last = ss.engine, ss.q, ss.last
    if last["ok"]:
        st.markdown(f'<div class="fb fb-ok">🎉 Correct! +{last["pts"]} points ({last["secs"]:.1f}s)</div>',
                    unsafe_allow_html=True)
    else:
        head = "⏰ Time is up! Counted as wrong." if last["timeout"] else "❌ Wrong answer."
        st.markdown(T.clean(f'<div class="fb fb-bad">{head} Correct answer: {T.esc(q["answer"])}</div>'),
                    unsafe_allow_html=True)
    if q["explanation"] and q["explanation"] != "nan":
        st.markdown(T.clean(f'<div class="expl">💡 <b>Explanation:</b> {T.esc(q["explanation"])}</div>'),
                    unsafe_allow_html=True)
    if e.level_change == "up":
        st.success("🤖 AI: Level UP! The questions will get harder now. 📈")
    elif e.level_change == "down":
        st.info("🤖 AI: Difficulty lowered a little so you can build confidence. 📉")
    if e.lives is not None:
        st.write("Lives:", "❤️" * e.lives + "🖤" * (3 - e.lives))
    st.write("")
    finished = e.is_over()
    if st.button("🏁 See Results" if finished else "Next ➡️"):
        nxt = None if finished else e.next_question()
        if nxt is None:
            ss.stage = "result"
        else:
            ss.q, ss.hidden, ss.t0 = nxt, [], time.time()
            ss.stage = "question"
        st.rerun()


# ------------------------------------------------------------ RESULT
def result():
    e, user = ss.engine, ss.user
    if "result" not in ss:
        before = db.get_player_stats(user)
        db.save_game(user, e.mode, ss.game_cat, e.score, e.history, e.max_streak, e.duration())
        after = db.get_player_stats(user)
        new = db.add_achievements(user, check_achievements(e, after))
        ss.result = {"before": before, "after": after, "new": new, "shown": False}
    res = ss.result
    r0, r1 = rank_info(res["before"]["xp"]), rank_info(res["after"]["xp"])
    T.hero(f"Game Over, {user}!", f"{MODES[e.mode]['icon']} {e.mode} complete - {len(e.history)} questions answered", "play")
    c1, c2 = st.columns([1, 3])
    c1.markdown(f'<div class="grade">{e.grade()}</div>', unsafe_allow_html=True)
    with c2:
        T.stat_row([("Score", e.score, "⭐", "#6366f1"), ("Accuracy", f"{e.accuracy():.0f}%", "🎯", "#22c55e"),
                    ("Best Streak", e.max_streak, "🔥", "#f97316"), ("Avg Time", f"{e.avg_time():.1f}s", "⏱️", "#06b6d4")])
    if not res["shown"]:
        res["shown"] = True
        if e.accuracy() >= 80:
            st.balloons()
    st.markdown(T.clean(f'<br><b>{r1["icon"]} {r1["name"]}</b> &nbsp; +{e.score} XP '
                        f'(total {res["after"]["xp"]})' + T.xp_bar(r1["pct"])), unsafe_allow_html=True)
    if r1["index"] > r0["index"]:
        st.success(f"🎊 RANK UP! You are now {r1['icon']} {r1['name']}!")
        st.snow()
    if res["new"]:
        st.subheader("🏅 New Achievements!")
        for a in res["new"]:
            st.success(a)
    st.subheader("🤖 AI Feedback")
    for m in ai_feedback(db.get_answers(user)):
        st.write(m)
    wrong = [h for h in e.history if not h["correct"]]
    if wrong:
        with st.expander(f"🔍 Review your mistakes ({len(wrong)})"):
            st.dataframe(pd.DataFrame(wrong)[["question", "chosen", "answer", "explanation"]]
                         .rename(columns={"question": "Question", "chosen": "Your answer",
                                          "answer": "Correct answer", "explanation": "Why"}),
                         use_container_width=True, hide_index=True)
    b1, b2, b3 = st.columns(3)
    b1.button("🔄 Play Again", on_click=reset, use_container_width=True)
    b2.button("📊 View Dashboard", use_container_width=True,
              on_click=lambda: (reset(), ss.update(nav=T.NAV_DASH)))
    b3.download_button("⬇️ Download Game CSV", pd.DataFrame(e.history).to_csv(index=False),
                       "my_game.csv", "text/csv", use_container_width=True)
