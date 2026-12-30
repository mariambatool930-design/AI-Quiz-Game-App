"""EDA / ANALYTICS - Matplotlib + Seaborn charts (different colours for each page)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", font_scale=0.95)
LEVEL_MAP = {"Easy": 1, "Medium": 2, "Hard": 3}
ORDER = ["Easy", "Medium", "Hard"]
DIFF_COLORS = {"Easy": "#86efac", "Medium": "#fbbf24", "Hard": "#f87171"}


def prepare(df):
    d = df.copy()
    d["difficulty_level"] = d["difficulty"].map(LEVEL_MAP)
    d["result"] = d["correct"].map({1: "Correct", 0: "Wrong"})
    return d


def _labels(ax, fmt="%.0f%%"):
    for c in ax.containers:
        ax.bar_label(c, fmt=fmt, padding=3, fontsize=9)


def accuracy_by_category(df, palette="crest"):
    d = df.groupby("category")["correct"].mean().mul(100).reset_index()
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(data=d, x="category", y="correct", hue="category", palette=palette, legend=False, ax=ax)
    _labels(ax)
    ax.set(title="Accuracy % by Category", xlabel="", ylabel="Accuracy %", ylim=(0, 112))
    plt.setp(ax.get_xticklabels(), rotation=12)
    fig.tight_layout()
    return fig


def accuracy_by_difficulty(df, palette=None):
    d = df.groupby("difficulty")["correct"].mean().mul(100).reindex(ORDER).dropna().reset_index()
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(data=d, x="difficulty", y="correct", hue="difficulty",
                palette=palette or DIFF_COLORS, legend=False, ax=ax)
    _labels(ax)
    ax.set(title="Accuracy % by Difficulty", xlabel="", ylabel="Accuracy %", ylim=(0, 112))
    fig.tight_layout()
    return fig


def radar_skills(df, color="#14b8a6"):
    acc = df.groupby("category")["correct"].mean() * 100
    if len(acc) < 3:
        return None
    labels = list(acc.index)
    vals = list(acc.values) + [acc.values[0]]
    ang = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    ang += ang[:1]
    fig = plt.figure(figsize=(5, 4.6))
    ax = fig.add_subplot(111, polar=True)
    ax.plot(ang, vals, color=color, linewidth=2.5)
    ax.fill(ang, vals, color=color, alpha=0.3)
    ax.set_xticks(ang[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_title("Skill Radar", pad=18)
    fig.tight_layout()
    return fig


def mode_donut(sessions, palette="Set2"):
    c = sessions["mode"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(c.values, labels=c.index, autopct="%1.0f%%", startangle=90,
           colors=sns.color_palette(palette, len(c)), wedgeprops={"width": 0.42, "edgecolor": "white"})
    ax.set_title("Games by Mode")
    fig.tight_layout()
    return fig


def time_distribution(df, colors=("#22c55e", "#ef4444")):
    d = prepare(df)
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(data=d, x="time_taken", hue="result", bins=15, multiple="stack",
                 palette={"Correct": colors[0], "Wrong": colors[1]}, ax=ax)
    ax.set(title="Answer Time Distribution", xlabel="Seconds", ylabel="Count")
    fig.tight_layout()
    return fig


def time_box_by_difficulty(df, palette=None):
    d = df.copy()
    order = [o for o in ORDER if o in d["difficulty"].unique()]
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=d, x="difficulty", y="time_taken", order=order, hue="difficulty", hue_order=order,
                palette=palette or DIFF_COLORS, legend=False, ax=ax)
    ax.set(title="Time Taken by Difficulty", xlabel="", ylabel="Seconds")
    fig.tight_layout()
    return fig


def correlation_heatmap(df, cmap="coolwarm"):
    d = prepare(df)[["correct", "time_taken", "difficulty_level"]]
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(d.corr(), annot=True, fmt=".2f", cmap=cmap, vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation Heatmap")
    fig.tight_layout()
    return fig


def category_difficulty_heatmap(df, cmap="YlGnBu"):
    p = df.pivot_table(index="category", columns="difficulty", values="correct", aggfunc="mean")
    p = p.reindex(columns=[c for c in ORDER if c in p.columns]) * 100
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(p, annot=True, fmt=".0f", cmap=cmap, ax=ax)
    ax.set(title="Accuracy % (Category x Difficulty)", xlabel="", ylabel="")
    fig.tight_layout()
    return fig


def predict_next_accuracy(sessions):
    """Simple AI: predicts the next game accuracy from the linear trend (numpy polyfit)."""
    if len(sessions) < 3:
        return None, None
    y = sessions.sort_values("played_at")["accuracy"].tail(10).to_numpy(dtype=float)
    x = np.arange(len(y))
    slope, intercept = np.polyfit(x, y, 1)
    return float(np.clip(slope * len(y) + intercept, 0, 100)), float(slope)


def progress_over_time(sessions, color="#0ea5e9"):
    s = sessions.sort_values("played_at").reset_index(drop=True)
    s["game_no"] = np.arange(1, len(s) + 1)
    s["avg3"] = s["accuracy"].rolling(3, min_periods=1).mean()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(s["game_no"], s["accuracy"], "o-", color=color, alpha=0.55, label="Accuracy")
    ax.plot(s["game_no"], s["avg3"], linewidth=3, color="#f97316", label="3-game average")
    if len(s) >= 3:
        z = np.polyfit(s["game_no"], s["accuracy"], 1)
        ax.plot(s["game_no"], np.polyval(z, s["game_no"]), "--", color="gray", label="Trend")
    ax.set(title="Accuracy Progress", xlabel="Game number", ylabel="Accuracy %", ylim=(0, 105))
    ax.legend()
    fig.tight_layout()
    return fig


def score_distribution(sessions, color="#8b5cf6"):
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(sessions["score"], bins=10, kde=len(sessions) > 5, color=color, ax=ax)
    ax.set(title="Score Distribution", xlabel="Score", ylabel="Games")
    fig.tight_layout()
    return fig


def activity_by_day(sessions, color="#14b8a6"):
    d = pd.to_datetime(sessions["played_at"]).dt.date.value_counts().sort_index().tail(14)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar([str(x)[5:] for x in d.index], d.values, color=color)
    ax.set(title="Games per Day (last 14 days)", xlabel="", ylabel="Games")
    plt.setp(ax.get_xticklabels(), rotation=45)
    fig.tight_layout()
    return fig


def questions_eda(qdf, colors=("#86efac", "#22c55e", "#166534")):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.countplot(data=qdf, x="category", hue="difficulty", hue_order=ORDER, palette=list(colors), ax=ax)
    ax.set(title="Question Bank: Category vs Difficulty", xlabel="", ylabel="Questions")
    plt.setp(ax.get_xticklabels(), rotation=12)
    fig.tight_layout()
    return fig


def question_length_hist(qdf, palette="Greens"):
    d = qdf.copy()
    d["q_len"] = d["question"].str.len()
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(data=d, x="q_len", hue="difficulty", hue_order=ORDER, multiple="stack", bins=12,
                 palette=DIFF_COLORS, ax=ax)
    ax.set(title="Question Length (characters)", xlabel="Characters", ylabel="Questions")
    fig.tight_layout()
    return fig
