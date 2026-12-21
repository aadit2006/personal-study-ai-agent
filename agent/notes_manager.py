import json
from datetime import date
from pathlib import Path

# Where our notes live on disk (long-term memory)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
NOTES_FILE = DATA_DIR / "notes.json"


def _ensure_storage():
    """Create the data/ folder and an empty notes.json file if they don't exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not NOTES_FILE.exists():
        NOTES_FILE.write_text("[]", encoding="utf-8")


def load_notes() -> list[dict]:
    """Read all saved notes from data/notes.json."""
    _ensure_storage()
    try:
        return json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_note(subject: str, topic: str, content: str, note_date: str | None = None) -> dict:
    """Save a new note organized by subject, topic, and date."""
    notes = load_notes()
    new_note = {
        "id": len(notes) + 1,
        "subject": subject.strip(),
        "topic": topic.strip(),
        "date": note_date or date.today().isoformat(),
        "content": content.strip(),
    }
    notes.append(new_note)
    NOTES_FILE.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    return new_note


def get_organized_notes() -> dict[str, list[dict]]:
    """Group all saved notes by subject so they are easy to browse."""
    notes = load_notes()
    grouped: dict[str, list[dict]] = {}
    for note in notes:
        subject = note.get("subject", "General")
        grouped.setdefault(subject, []).append(note)
    return grouped
