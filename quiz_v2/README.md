# 🧠 AI Smart Quiz Arena

An adaptive quiz game with a timer on every question, XP/ranks, achievements, a leaderboard and a
full analytics dashboard. Built with **Python, Streamlit, SQLite, Pandas, NumPy, Matplotlib and Seaborn**.

## How to run (Windows / VS Code)
```
pip install -r requirements.txt
python -m streamlit run app.py
```
Open `http://localhost:8501`, register an account (username: alphabets only), then open
**Sidebar > Admin Tools > Add demo data** to fill the dashboard charts.

## Game rules
- Every question has a **timer** (Classic 30s, Blitz 15s, Survival 20s, Daily 30s).
  If you do not answer in time the answer is counted as **wrong**.
- The game **ends after the chosen number of questions** (5-15 in Classic/Blitz, 5 in Daily Challenge).
  In Survival it ends when you lose all 3 lives or after 20 questions.
- Lifelines: one 50-50 and one Skip per game (no Skip in Daily Challenge).
- Points = difficulty points + speed bonus + streak bonus, multiplied by the mode multiplier.

## Features
1. Login / Register / Guest (PBKDF2 hashed passwords, alphabet-only usernames)
2. 4 modes: Classic Adaptive, Timed Blitz, Survival, Daily Challenge
3. Live countdown timer on every question (timeout = wrong)
4. Adaptive AI difficulty (2 correct = harder, 2 wrong = easier)
5. Explanations after every answer + mistake review
6. XP, 6 ranks (Rookie to Legend), achievements (8)
7. Leaderboard with podium and filters
8. Dashboard with 12 charts + AI prediction of the next accuracy
9. EDA Lab (Load, Clean, Describe, Visualize, Insights)
10. Question Manager (add questions from the UI)
11. A different colour theme for every page

## Folder structure
```
app.py                  Entry point, sidebar, navigation
frontend/theme.py       Colour themes, CSS animations, UI components
frontend/p_*.py         Pages: login, play, dashboard, leaderboard, profile, eda, manager, about
backend/database.py     SQLite: users, sessions, answers, achievements
backend/auth.py         Login / register
backend/quiz_engine.py  Modes, timer rules, adaptive AI, scoring, XP, achievements
backend/analytics.py    Matplotlib + Seaborn charts, trend prediction
data/questions.csv      48 questions with explanations
```

## Presentation outline (10 slides)
1 Title  2 Problem  3 Solution  4 Architecture  5 Game modes and rules  6 AI logic
7 Live demo  8 EDA + Dashboard  9 Challenges and learnings  10 Future scope

## Possible teacher questions
- **Where is the AI?** Adaptive difficulty, weak-topic detection, and a linear-regression (numpy polyfit) prediction of the next accuracy.
- **Is the password safe?** Yes. PBKDF2 with a random salt; the plain password is never stored.
- **Where is the data stored?** `data/quiz_v2.db` (SQLite).
- **How do I add questions?** Question Manager page or edit `data/questions.csv`.
