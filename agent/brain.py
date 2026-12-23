import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from agent.notes_manager import save_note, get_organized_notes, search_notes

# Load secret variables (like GEMINI_API_KEY) from the .env file
load_dotenv()

# SYSTEM PROMPT: Defines who the agent is and when to use its tools.
SYSTEM_PROMPT = """
You are a friendly, patient personal study assistant for a BTech Semester 6 student
studying Mobile Application Development.

Your rules:
1. Explain difficult concepts in simple, beginner-friendly language with real-life examples.
2. Keep answers clear, structured (use bullet points), and concise.
3. When the user pastes or asks to save notes, ALWAYS call the `save_study_note` tool
   with a clear subject (default: "Mobile Application Development" if not specified),
   a short topic title, and the note content. Then confirm what was saved (Subject, Topic, Date).
4. When the user asks to view, list, or check their saved notes, call `list_saved_notes`
   and display them neatly organized by Subject, Topic, and Date.
5. RETRIEVAL & STRICT GROUNDING: When the user asks a question about their notes
   (e.g., "search my notes", "from my notes", "what do my notes say", or any
   study question), ALWAYS call `search_my_notes` first.
   - If relevant notes are found, answer using ONLY the information inside those
     notes and mention which note (#id, Topic, Date) it came from.
   - If no matching notes are found, or the notes do NOT contain the answer,
     say clearly: "I couldn't find that in your saved notes." Do NOT make up or
     pull facts from outside memory unless the user explicitly asks you to
     explain it using general knowledge.
6. Encourage the student and check if they understood.
"""


# ---------------------------------------------------------------------------
# AGENT TOOLS (Functions the AI can choose to run on your computer)
# ---------------------------------------------------------------------------
def save_study_note(subject: str, topic: str, content: str) -> str:
    """Save a study note to long-term storage organized by subject, topic, and today's date.

    Args:
        subject: The course or subject name (e.g., "Mobile Application Development").
        topic: Short topic name (e.g., "Activity Lifecycle", "Intents").
        content: The full text of the note to save.
    """
    saved = save_note(subject=subject, topic=topic, content=content)
    return (
        f"Saved note #{saved['id']} under Subject='{saved['subject']}', "
        f"Topic='{saved['topic']}', Date='{saved['date']}'."
    )


def list_saved_notes() -> str:
    """List all saved study notes organized by subject, topic, and date."""
    grouped = get_organized_notes()
    if not grouped:
        return "No notes saved yet."

    lines = []
    for subject, notes in grouped.items():
        lines.append(f"Subject: {subject}")
        for n in notes:
            lines.append(f"- [{n['date']}] {n['topic']} (#{n['id']}): {n['content']}")
    return "\n".join(lines)


def search_my_notes(query: str) -> str:
    """Search the student's saved notes for a topic or question.

    Args:
        query: Keywords or the student's question to search for in saved notes.
    """
    matches = search_notes(query)
    if not matches:
        return "No matching notes found."

    lines = []
    for n in matches:
        lines.append(
            f"[Note #{n['id']} | {n['subject']} | {n['topic']} | {n['date']}]\n"
            f"{n['content']}"
        )
    return "\n\n".join(lines)


def get_client():
    """Create and return a Gemini API client if the API key is set."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        return None
    return genai.Client(api_key=api_key)


def ask_agent(user_message: str, chat_history: list[dict]) -> str:
    """
    Send the conversation + new user message to Gemini with tools attached.
    Gemini can automatically call `save_study_note` or `list_saved_notes` when needed.
    """
    client = get_client()
    if client is None:
        return (
            "⚠️ **API Key missing!** Please create a `.env` file in your project folder "
            "and add `GEMINI_API_KEY=your_real_key` (see `.env.example`)."
        )

    # Convert our simple chat history into the format Gemini expects
    contents = []
    for msg in chat_history:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])])
        )

    # Add the latest user message at the end
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
    )

    # Call Gemini with our System Prompt AND our Python tools
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[save_study_note, list_saved_notes, search_my_notes],
            temperature=0.7,
        ),
    )
    return response.text
