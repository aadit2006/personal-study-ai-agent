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


# Common filler words we ignore when searching notes
_STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "in", "on", "at", "to",
    "for", "of", "and", "or", "my", "me", "notes", "note", "about", "what",
    "how", "why", "when", "where", "which", "who", "from", "using", "only",
    "search", "find", "tell", "say", "does", "do", "can", "you", "explain",
}


def search_notes(query: str, max_results: int = 5) -> list[dict]:
    """
    Search saved notes by matching keywords from the user's question.
    Scores matches in subject/topic higher than matches in content.
    """
    notes = load_notes()
    if not notes:
        return []

    # Break the query into meaningful lowercase keywords
    raw_words = [w.strip("?.,!\"'()[]{}:;") for w in query.lower().split()]
    keywords = [w for w in raw_words if w and w not in _STOP_WORDS]
    if not keywords:
        return []

    scored: list[tuple[int, dict]] = []
    for note in notes:
        subject_text = note.get("subject", "").lower()
        topic_text = note.get("topic", "").lower()
        content_text = note.get("content", "").lower()

        score = 0
        for kw in keywords:
            if kw in topic_text:
                score += 3  # Topic match is strongest
            if kw in subject_text:
                score += 2  # Subject match is second strongest
            if kw in content_text:
                score += 1  # Content match

        if score > 0:
            scored.append((score, note))

    # Highest score first
    scored.sort(key=lambda item: item[0], reverse=True)
    return [note for _, note in scored[:max_results]]


def get_notes_for_study(filter_text: str = "") -> list[dict]:
    """
    Return all notes matching a subject or topic name (case-insensitive).
    If filter_text is empty or 'all', return every saved note.
    """
    notes = load_notes()
    clean = filter_text.strip().lower()
    if not clean or clean in {"all", "everything"}:
        return notes

    matched = [
        n for n in notes
        if clean in n.get("subject", "").lower() or clean in n.get("topic", "").lower()
    ]
    # Fall back to keyword search if exact subject/topic substring didn't match
    return matched if matched else search_notes(filter_text, max_results=10)
