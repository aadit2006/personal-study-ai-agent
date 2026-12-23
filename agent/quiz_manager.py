import json
from datetime import date
from pathlib import Path

# Where quiz scores and weak-topic memory live on disk
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PROGRESS_FILE = DATA_DIR / "progress.json"


def _ensure_storage():
    """Create data/ and an empty progress.json if they don't exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not PROGRESS_FILE.exists():
        PROGRESS_FILE.write_text("{}", encoding="utf-8")


def load_progress() -> dict[str, dict]:
    """Load topic-by-topic quiz stats from data/progress.json."""
    _ensure_storage()
    try:
        return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def record_quiz_result(topic: str, is_correct: bool) -> dict:
    """Record whether the student answered a question correctly for a given topic."""
    progress = load_progress()
    clean_topic = topic.strip() or "General"

    stats = progress.get(
        clean_topic,
        {"correct": 0, "wrong": 0, "last_practiced": date.today().isoformat()},
    )
    if is_correct:
        stats["correct"] += 1
    else:
        stats["wrong"] += 1
    stats["last_practiced"] = date.today().isoformat()

    progress[clean_topic] = stats
    PROGRESS_FILE.write_text(json.dumps(progress, indent=2), encoding="utf-8")
    return stats


def get_weak_topics() -> list[dict]:
    """
    Return all practiced topics sorted from weakest (lowest accuracy) to strongest.
    A topic is flagged as weak if accuracy < 70% or it has more wrong than right answers.
    """
    progress = load_progress()
    report = []
    for topic, stats in progress.items():
        correct = stats.get("correct", 0)
        wrong = stats.get("wrong", 0)
        total = correct + wrong
        if total == 0:
            continue
        accuracy = round((correct / total) * 100)
        report.append(
            {
                "topic": topic,
                "correct": correct,
                "wrong": wrong,
                "accuracy": accuracy,
                "is_weak": accuracy < 70,
                "last_practiced": stats.get("last_practiced", ""),
            }
        )

    # Lowest accuracy first so weak topics appear at the top
    report.sort(key=lambda item: (item["accuracy"], -item["wrong"]))
    return report
