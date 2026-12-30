"""BACKEND - Database layer (SQLite).
Tables: users, sessions (one per game), answers (one per question), achievements."""
import os
import random
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "quiz_v2.db")
CATEGORIES = ["Python", "Science", "General Knowledge", "AI & Computer"]
MODE_NAMES = ["Classic Adaptive", "Timed Blitz", "Survival", "Daily Challenge"]
ALL = ("Everyone", "All", None, "")


def _conn():
    return sqlite3.connect(DB_PATH)


def _df(sql, params=()):
    with closing(_conn()) as c:
        return pd.read_sql_query(sql, c, params=params)


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with closing(_conn()) as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users(
                username TEXT PRIMARY KEY, pw_hash TEXT, salt TEXT,
                avatar TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS sessions(
                id INTEGER PRIMARY KEY AUTOINCREMENT, player TEXT, mode TEXT,
                category TEXT, score INTEGER, total INTEGER, correct INTEGER,
                accuracy REAL, max_streak INTEGER, duration REAL, played_at TEXT);
            CREATE TABLE IF NOT EXISTS answers(
                id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, player TEXT,
                qid INTEGER, category TEXT, difficulty TEXT, correct INTEGER,
                time_taken REAL, played_at TEXT);
            CREATE TABLE IF NOT EXISTS achievements(
                player TEXT, name TEXT, earned_at TEXT, UNIQUE(player, name));
            """)
        c.commit()


# ---------------- users ----------------
def create_user(username, pw_hash, salt, avatar):
    try:
        with closing(_conn()) as c:
            c.execute("INSERT INTO users VALUES(?,?,?,?,?)",
                      (username, pw_hash, salt, avatar, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            c.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def get_user(username):
    with closing(_conn()) as c:
        return c.execute("SELECT username,pw_hash,salt,avatar FROM users WHERE username=?", (username,)).fetchone()


# ---------------- games ----------------
def _insert_game(c, player, mode, category, score, history, max_streak, duration, stamp):
    total = len(history)
    correct = sum(1 for h in history if h["correct"])
    acc = round(100 * correct / total, 1) if total else 0
    cur = c.execute(
        """INSERT INTO sessions(player,mode,category,score,total,correct,accuracy,max_streak,duration,played_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (player, mode, category, score, total, correct, acc, max_streak, round(duration, 1), stamp))
    sid = cur.lastrowid
    c.executemany(
        """INSERT INTO answers(session_id,player,qid,category,difficulty,correct,time_taken,played_at)
           VALUES(?,?,?,?,?,?,?,?)""",
        [(sid, player, h.get("qid", 0), h["category"], h["difficulty"], int(h["correct"]),
          round(h["time"], 2), stamp) for h in history])
    return sid


def save_game(player, mode, category, score, history, max_streak, duration):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with closing(_conn()) as c:
        sid = _insert_game(c, player, mode, category, score, history, max_streak, duration, stamp)
        c.commit()
    return sid


def get_answers(player=None):
    if player in ALL:
        return _df("SELECT * FROM answers")
    return _df("SELECT * FROM answers WHERE player=?", (player,))


def get_sessions(player=None):
    if player in ALL:
        return _df("SELECT * FROM sessions ORDER BY played_at")
    return _df("SELECT * FROM sessions WHERE player=? ORDER BY played_at", (player,))


def get_player_stats(player):
    s = get_sessions(player)
    if s.empty:
        return {"games": 0, "xp": 0, "best": 0, "accuracy": 0.0, "max_streak": 0}
    return {"games": len(s), "xp": int(s["score"].sum()), "best": int(s["score"].max()),
            "accuracy": float(s["accuracy"].mean()), "max_streak": int(s["max_streak"].max())}


def get_leaderboard(mode=None, category=None, limit=10):
    where, params = [], []
    if mode and mode != "All":
        where.append("mode=?"); params.append(mode)
    if category and category != "All":
        where.append("category=?"); params.append(category)
    w = ("WHERE " + " AND ".join(where)) if where else ""
    sql = f"""SELECT player AS Player, MAX(score) AS "Best Score", SUM(score) AS "Total XP",
                     COUNT(*) AS Games, ROUND(AVG(accuracy),1) AS "Avg Accuracy %"
              FROM sessions {w} GROUP BY player
              ORDER BY "Best Score" DESC, "Total XP" DESC LIMIT ?"""
    return _df(sql, tuple(params) + (limit,))


def daily_done(player):
    with closing(_conn()) as c:
        n = c.execute(
            """SELECT COUNT(*) FROM sessions WHERE player=? AND mode='Daily Challenge'
               AND date(played_at)=date('now','localtime')""", (player,)).fetchone()[0]
    return n > 0


# ---------------- achievements ----------------
def add_achievements(player, names):
    new = []
    with closing(_conn()) as c:
        for n in names:
            cur = c.execute("INSERT OR IGNORE INTO achievements VALUES(?,?,?)",
                            (player, n, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            if cur.rowcount:
                new.append(n)
        c.commit()
    return new


def get_achievements(player):
    with closing(_conn()) as c:
        rows = c.execute("SELECT name, earned_at FROM achievements WHERE player=?", (player,)).fetchall()
    return {n: d for n, d in rows}


# ---------------- admin tools ----------------
def clear_data():
    with closing(_conn()) as c:
        for t in ("sessions", "answers", "achievements"):
            c.execute(f"DELETE FROM {t}")
        c.commit()


def seed_demo_data(games_per_player=14):
    """Creates demo data so the dashboard and EDA charts have something to show."""
    rnd = random.Random(7)
    chance = {"Easy": 0.88, "Medium": 0.62, "Hard": 0.4}
    pts = {"Easy": 10, "Medium": 20, "Hard": 30}
    with closing(_conn()) as c:
        for player in ["Ali", "Sara", "Ahmed", "Fatima"]:
            skill = rnd.uniform(-0.1, 0.15)
            for g in range(games_per_player):
                when = datetime.now() - timedelta(days=games_per_player - g, hours=rnd.randint(0, 5))
                cat = rnd.choice(CATEGORIES)
                mode = rnd.choice(MODE_NAMES)
                hist, score, streak, best = [], 0, 0, 0
                for _ in range(8):
                    diff = rnd.choice(list(chance))
                    ok = rnd.random() < chance[diff] + skill + g * 0.01
                    t = max(1.5, rnd.gauss(7 if ok else 11, 3))
                    hist.append({"qid": 0, "category": cat, "difficulty": diff, "correct": ok, "time": t})
                    streak = streak + 1 if ok else 0
                    best = max(best, streak)
                    if ok:
                        score += pts[diff] + (5 if t < 8 else 0) + min(streak, 5) * 2
                _insert_game(c, player, mode, cat, score, hist, best, sum(h["time"] for h in hist),
                             when.strftime("%Y-%m-%d %H:%M:%S"))
        c.commit()
