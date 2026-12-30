"""PAGE: Login / Register / Guest"""
import streamlit as st

from backend import auth
from frontend import theme as T

ss = st.session_state
AVATARS = ["🙂", "😎", "🤓", "🦁", "🐯", "🦊", "🐼", "🚀", "🎯", "👩‍🎓", "👨‍🎓", "🧠"]


def render():
    T.inject("login")
    T.hero("AI Smart Quiz Arena", "Log in to save your XP, rank and achievements", "login")
    t1, t2, t3 = st.tabs(["🔑 Login", "📝 Register", "🎭 Guest"])
    with t1:
        u = st.text_input("Username", key="l_u")
        p = st.text_input("Password", type="password", key="l_p")
        if st.button("Login"):
            ok, msg, avatar = auth.login(u, p)
            if ok:
                ss.user, ss.avatar = u.strip(), avatar
                st.rerun()
            else:
                st.error(msg)
    with t2:
        u = st.text_input("Choose a username (alphabets only, 3-20 letters)", key="r_u")
        p = st.text_input("Password (min 4 characters)", type="password", key="r_p")
        av = st.selectbox("Choose an avatar", AVATARS, key="r_a")
        if st.button("Create account"):
            ok, msg = auth.register(u, p, av)
            (st.success if ok else st.error)(msg)
    with t3:
        st.info("You can play as a guest. Your scores are saved under the name 'Guest'.")
        if st.button("Play as Guest"):
            ss.user, ss.avatar = "Guest", "🎭"
            st.rerun()
