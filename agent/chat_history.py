import json
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CHATS_FILE = DATA_DIR / "chats.json"


def _ensure_file():
    """Create data/ and chats.json if they don't exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CHATS_FILE.exists():
        CHATS_FILE.write_text("[]", encoding="utf-8")


def load_chats() -> list[dict]:
    """Load all saved conversations from data/chats.json."""
    _ensure_file()
    try:
        return json.loads(CHATS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_chat(chat_id: str, messages: list[dict]) -> str:
    """Save or update a conversation in data/chats.json."""
    if not messages:
        return chat_id

    chats = load_chats()
    first_user_msg = next((m["content"] for m in messages if m["role"] == "user"), "New Chat")
    title = first_user_msg.strip().replace("\n", " ")[:30]
    if len(first_user_msg.strip()) > 30:
        title += "..."

    today_iso = date.today().isoformat()
    time_str = datetime.now().strftime("%H:%M")

    for chat in chats:
        if chat["id"] == chat_id:
            chat["title"] = title
            chat["date"] = today_iso
            chat["time"] = time_str
            chat["messages"] = messages
            CHATS_FILE.write_text(json.dumps(chats, indent=2, ensure_ascii=False), encoding="utf-8")
            return chat_id

    chats.insert(
        0,
        {
            "id": chat_id or str(uuid.uuid4())[:8],
            "title": title,
            "date": today_iso,
            "time": time_str,
            "messages": messages,
        },
    )
    CHATS_FILE.write_text(json.dumps(chats, indent=2, ensure_ascii=False), encoding="utf-8")
    return chat_id


def get_grouped_chats() -> dict[str, list[dict]]:
    """Group saved chats into Today, Yesterday, and Earlier (like Antigravity's sidebar)."""
    chats = load_chats()
    today_str = date.today().isoformat()
    yesterday_str = (date.today() - timedelta(days=1)).isoformat()

    groups: dict[str, list[dict]] = {"Today": [], "Yesterday": [], "Earlier": []}
    for chat in chats:
        chat_date = chat.get("date", "")
        if chat_date == today_str:
            groups["Today"].append(chat)
        elif chat_date == yesterday_str:
            groups["Yesterday"].append(chat)
        else:
            groups["Earlier"].append(chat)

    # Return only non-empty groups
    return {label: items for label, items in groups.items() if items}


def delete_chat(chat_id: str) -> None:
    """Remove a specific chat from data/chats.json by its id."""
    chats = load_chats()
    remaining = [c for c in chats if c.get("id") != chat_id]
    CHATS_FILE.write_text(json.dumps(remaining, indent=2, ensure_ascii=False), encoding="utf-8")
