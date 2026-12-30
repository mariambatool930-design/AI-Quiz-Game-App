"""BACKEND - Quiz engine (AI brain).
Modes, adaptive difficulty, per-question timer, lives, XP/ranks, achievements, AI feedback, question manager."""
import os
import random
from datetime import date

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS_PATH = os.path.join(BASE_DIR, "data", "questions.csv")
LEVELS = ["Easy", "Medium", "Hard"]
BASE_POINTS = {"Easy": 10, "Medium": 20, "Hard": 30}

# Every mode has a timer: if you do not answer in time, the answer is WRONG.
MODES = {
    "Classic Adaptive": {"icon": "🧠", "time": 30, "lives": None, "mult": 1.0,
                         "desc": "The AI adapts the difficulty: 2 correct answers = harder questions, 2 wrong = easier ones."},
    "Timed Blitz": {"icon": "⚡", "time": 15, "lives": None, "mult": 1.5,
                    "desc": "Only 15 seconds per question! Faster answers earn more points (x1.5)."},
    "Survival": {"icon": "❤️", "time": 20, "lives": 3, "mult": 1.2,
                 "desc": "You have 3 lives. A wrong answer or a timeout costs one life (x1.2 points)."},
    "Daily Challenge": {"icon": "📅", "time": 30, "lives": None, "mult": 1.0,
                        "desc": "Today's 5 fixed questions, the same for every player. One attempt per day!"},
}

RANKS = [(0, "Rookie", "🌱"), (200, "Learner", "📘"), (600, "Scholar", "🎓"),
         (1200, "Expert", "🧠"), (2500, "Genius", "⚡"), (5000, "Legend", "👑")]

ACHIEVEMENTS = {
    "🏆 Perfect Score": "Answer every question correctly (5+ questions)",
    "🔥 On Fire": "Get a streak of 5 correct answers",
    "⚡ Speed Demon": "Average under 6 seconds with 60%+ accuracy",
    "🧠 Hard Hitter": "Answer 3 Hard questions correctly in one game",
    "🛡️ Survivor": "Answer 10 questions in Survival mode",
    "📅 Daily Champion": "Score 80%+ in the Daily Challenge",
    "🎮 Veteran": "Complete 10 games",
    "👑 High Roller": "Score 300+ points in one game",
}

QUOTES = [
    "Practice makes progress, not perfection. 💪",
    "Every mistake is a lesson in disguise. 📚",
    "Think fast, think right! ⚡",
    "Today's question is tomorrow's success. 🌟",
    "Data tells the story - you just have to listen. 📊",
]


def load_questions():
    return pd.read_csv(QUESTIONS_PATH)


def rules_text(mode, total):
    """Human readable game rules shown before the game starts."""
    cfg = MODES[mode]
    lines = [f"⏱️ **{cfg['time']} seconds** per question - if time runs out the answer is counted as **wrong**."]
    if mode == "Survival":
        lines.append(f"🏁 The game ends when you lose all **3 lives** or after **{total} questions**.")
    else:
        lines.append(f"🏁 The game ends after **{total} questions**.")
    lines.append("🎯 Lifelines: one 50-50 and one Skip per game." if mode != "Daily Challenge"
                 else "🎯 Lifeline: one 50-50 (no skips in the Daily Challenge).")
    return lines


def rank_info(xp):
    idx = max(i for i, r in enumerate(RANKS) if xp >= r[0])
    floor = RANKS[idx][0]
    nxt = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else None
    pct = 100 if nxt is None else int(100 * (xp - floor) / (nxt - floor))
    return {"name": RANKS[idx][1], "icon": RANKS[idx][2], "floor": floor, "next": nxt, "pct": pct, "index": idx}


class QuizEngine:
    def __init__(self, category="All", total=10, mode="Classic Adaptive"):
        cfg = MODES[mode]
        self.mode = mode
        df = load_questions()
        if category != "All":
            df = df[df["category"] == category]
        self.df = df.reset_index(drop=True)
        daily = mode == "Daily Challenge"
        self.rng = random.Random(date.today().isoformat()) if daily else random.Random()
        self.time_limit = cfg["time"]
        self.lives = cfg["lives"]
        self.mult = cfg["mult"]
        self.skips_left = 0 if daily else 1
        self.level = 0
        self.asked, self.history = [], []
        self.score = self.streak = self.max_streak = self.wrong_streak = self._up = 0
        self.level_change = None
        if daily:
            ids = []
            for diff, k in [("Easy", 2), ("Medium", 2), ("Hard", 1)]:
                pool = sorted(self.df[self.df["difficulty"] == diff]["id"].tolist())
                ids += self.rng.sample(pool, min(k, len(pool)))
            self.fixed, self.total = ids, len(ids)
        else:
            self.fixed, self.total = None, min(total, len(self.df))

    @property
    def level_name(self):
        return LEVELS[self.level]

    def is_over(self):
        return len(self.history) >= self.total or (self.lives is not None and self.lives <= 0)

    # ---------- ADAPTIVE question selection ----------
    def next_question(self):
        if self.is_over():
            return None
        if self.fixed is not None:
            left = [i for i in self.fixed if i not in self.asked]
            if not left:
                return None
            row = self.df[self.df["id"] == left[0]].iloc[0]
        else:
            left = self.df[~self.df["id"].isin(self.asked)]
            pool = left[left["difficulty"] == LEVELS[self.level]]
            if pool.empty:
                pool = left
            if pool.empty:
                return None
            row = pool.iloc[self.rng.randrange(len(pool))]
        self.asked.append(int(row["id"]))
        cols = {"A": "option_a", "B": "option_b", "C": "option_c", "D": "option_d"}
        options = [str(row[c]) for c in cols.values()]
        answer = str(row[cols[row["answer"]]])
        self.rng.shuffle(options)
        return {"id": int(row["id"]), "category": row["category"], "difficulty": row["difficulty"],
                "question": row["question"], "options": options, "answer": answer,
                "explanation": str(row.get("explanation", ""))}

    # ---------- Answer + scoring ----------
    def submit(self, q, chosen, seconds):
        """chosen=None means the time ran out (timeout = wrong answer)."""
        correct = chosen is not None and chosen == q["answer"] and seconds <= self.time_limit + 1
        points = 0
        self.level_change = None
        if correct:
            self.streak += 1
            self.max_streak = max(self.max_streak, self.streak)
            self.wrong_streak = 0
            self._up += 1
            base = BASE_POINTS[q["difficulty"]]
            speed = max(0, round(10 * (1 - seconds / self.time_limit)))   # faster = bigger bonus
            points = int((base + speed + min(self.streak, 5) * 2) * self.mult)
            if self._up >= 2 and self.level < 2:
                self.level += 1
                self._up = 0
                self.level_change = "up"
        else:
            self.streak = 0
            self._up = 0
            self.wrong_streak += 1
            if self.lives is not None:
                self.lives -= 1
            if self.wrong_streak >= 2 and self.level > 0:
                self.level -= 1
                self.wrong_streak = 0
                self.level_change = "down"
        self.score += points
        self.history.append({"qid": q["id"], "question": q["question"], "chosen": chosen or "(time out)",
                             "answer": q["answer"], "explanation": q["explanation"],
                             "category": q["category"], "difficulty": q["difficulty"],
                             "correct": correct, "time": seconds, "points": points})
        return correct, points

    def accuracy(self):
        return 100 * sum(h["correct"] for h in self.history) / len(self.history) if self.history else 0.0

    def avg_time(self):
        return sum(h["time"] for h in self.history) / len(self.history) if self.history else 0.0

    def duration(self):
        return sum(h["time"] for h in self.history)

    def grade(self):
        a = self.accuracy()
        return "A+" if a >= 90 else "A" if a >= 80 else "B" if a >= 65 else "C" if a >= 50 else "D"


def check_achievements(e, stats):
    """Which achievements were earned in this game (stats = player stats after saving)."""
    h, n = e.history, len(e.history)
    acc = e.accuracy()
    out = []
    if n >= 5 and acc == 100:
        out.append("🏆 Perfect Score")
    if e.max_streak >= 5:
        out.append("🔥 On Fire")
    if n and e.avg_time() < 6 and acc >= 60:
        out.append("⚡ Speed Demon")
    if sum(1 for x in h if x["correct"] and x["difficulty"] == "Hard") >= 3:
        out.append("🧠 Hard Hitter")
    if e.mode == "Survival" and n >= 10:
        out.append("🛡️ Survivor")
    if e.mode == "Daily Challenge" and acc >= 80:
        out.append("📅 Daily Champion")
    if stats["games"] >= 10:
        out.append("🎮 Veteran")
    if e.score >= 300:
        out.append("👑 High Roller")
    return out


def recommend_category(df):
    if df.empty:
        return None
    acc = df.groupby("category")["correct"].mean()
    return acc.idxmin() if len(acc) > 1 else None


def ai_feedback(df):
    """Personalised advice from the player's history."""
    if df.empty:
        return ["Not enough data yet - play a few more games."]
    acc = df.groupby("category")["correct"].mean() * 100
    strong, weak = acc.idxmax(), acc.idxmin()
    msgs = [f"💪 Strongest topic: {strong} ({acc[strong]:.0f}%)"]
    if weak != strong:
        msgs.append(f"📚 Needs practice: {weak} ({acc[weak]:.0f}%)")
    by_d = df.groupby("difficulty")["correct"].mean() * 100
    if "Hard" in by_d and by_d["Hard"] < 50:
        msgs.append(f"🎯 Your accuracy on Hard questions is {by_d['Hard']:.0f}% - strengthen the Medium level first.")
    t = df["time_taken"].mean()
    msgs.append(f"⏱️ Average answer time: {t:.1f}s. " + ("Very fast! Just keep an eye on accuracy." if t < 6
                else "Answer a little faster to earn a bigger speed bonus."))
    return msgs


# ---------- Question Manager ----------
def add_question(category, difficulty, question, options, correct_idx, explanation):
    if not category.strip() or not question.strip():
        return False, "Category and question cannot be empty."
    options = [o.strip() for o in options]
    if any(not o for o in options) or len(set(o.lower() for o in options)) < 4:
        return False, "Please enter 4 different options."
    df = load_questions()
    if question.strip().lower() in df["question"].str.lower().tolist():
        return False, "This question already exists."
    row = {"id": int(df["id"].max()) + 1, "category": category.strip(), "difficulty": difficulty,
           "question": question.strip().replace(",", " "),
           "option_a": options[0].replace(",", " "), "option_b": options[1].replace(",", " "),
           "option_c": options[2].replace(",", " "), "option_d": options[3].replace(",", " "),
           "answer": "ABCD"[correct_idx], "explanation": explanation.strip().replace(",", " ")}
    pd.concat([df, pd.DataFrame([row])], ignore_index=True).to_csv(QUESTIONS_PATH, index=False)
    return True, f"Question #{row['id']} added successfully!"
