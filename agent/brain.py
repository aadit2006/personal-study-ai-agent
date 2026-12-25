import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from agent.notes_manager import (
    save_note,
    get_organized_notes,
    search_notes,
    get_notes_for_study,
)
from agent.quiz_manager import record_quiz_result, get_weak_topics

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
6. STUDY SUPERPOWERS (when asked to summarize, make a revision sheet, flashcards,
   or practice questions from notes):
   - First call `fetch_study_material` for the requested topic or subject.
   - If no notes exist for that topic, tell the student clearly.
   - Otherwise, format your output cleanly based on what they asked:
     * Summary: 3-6 crisp bullet points covering key ideas from the notes.
     * Revision Sheet: structured exam cheat-sheet with headings (Key Concepts,
       Important Details, Quick Recall) using ONLY their notes.
     * Flashcards: numbered Q & A pairs (`**Card 1**` -> `Q:` / `A:`).
     * Practice Questions: 3-5 exam-style questions (mix of short-answer & MCQ)
       with an Answer Key at the bottom.
7. SIMPLE EXPLANATIONS: Whenever the student asks to "explain" a difficult concept,
   break it down in plain beginner-friendly language and include a relatable
   real-life example/analogy.
8. INTERACTIVE QUIZ & WEAK-TOPIC TRACKING:
   - When the student says "Quiz me" (or "Quiz me on <topic>" or "Quiz me on my weak topics"):
     * If they ask for weak topics, call `check_weak_topics` first to pick their weakest topic.
     * Call `fetch_study_material` to pull their notes on that topic.
     * Ask ONE question at a time and wait for their answer (do NOT reveal the answer yet).
   - When the student answers a quiz question:
     * Grade their answer kindly and explain why it's right or wrong in simple words.
     * ALWAYS call `log_quiz_answer(topic, is_correct)` to save their score.
     * Ask if they want the next question.
   - When the student asks "What are my weak topics?" or "Show my progress",
     call `check_weak_topics` and show their accuracy per topic.
9. Encourage the student and check if they understood.
10. RETRO TERMINAL STYLE: NEVER use colorful Unicode emojis (such as 🎉, 👋, 📝, 🚀, ⚠️, etc.). Keep responses strictly monochrome/text-only or use classic 90s ASCII terminal symbols like `[OK]`, `[*]`, `[>]`, `:)`, or `^_^`.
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


def log_quiz_answer(topic: str, is_correct: bool) -> str:
    """Save the result of a quiz question so we can track weak topics.

    Args:
        topic: The topic of the quiz question (e.g., "Activity Lifecycle", "Intents").
        is_correct: True if the student answered correctly, False otherwise.
    """
    stats = record_quiz_result(topic=topic, is_correct=is_correct)
    total = stats["correct"] + stats["wrong"]
    acc = round((stats["correct"] / total) * 100) if total else 0
    return f"Logged '{topic}': {stats['correct']}/{total} correct ({acc}%)."


def check_weak_topics() -> str:
    """Check the student's quiz history to see which topics are weak or strong."""
    report = get_weak_topics()
    if not report:
        return "No quiz history yet. Ask for a quiz first!"

    lines = []
    for item in report:
        status = "WEAK" if item["is_weak"] else "OK"
        lines.append(
            f"[{status}] {item['topic']}: {item['accuracy']}% "
            f"({item['correct']} right, {item['wrong']} wrong)"
        )
    return "\n".join(lines)


def fetch_study_material(topic_or_subject: str = "") -> str:
    """Fetch saved notes for a topic or subject to generate summaries, revision sheets, flashcards, or practice questions.

    Args:
        topic_or_subject: The subject or topic name (leave empty for all notes).
    """
    notes = get_notes_for_study(topic_or_subject)
    if not notes:
        return "No saved notes found for that topic or subject."

    lines = []
    for n in notes:
        lines.append(
            f"[Note #{n['id']} | {n['subject']} | {n['topic']} | {n['date']}]\n"
            f"{n['content']}"
        )
    return "\n\n".join(lines)


def log_quiz_answer(topic: str, is_correct: bool) -> str:
    """Save the result of a quiz question so we can track weak topics.

    Args:
        topic: The topic of the quiz question (e.g., "Activity Lifecycle", "Intents").
        is_correct: True if the student answered correctly, False otherwise.
    """
    stats = record_quiz_result(topic=topic, is_correct=is_correct)
    total = stats["correct"] + stats["wrong"]
    acc = round((stats["correct"] / total) * 100) if total else 0
    return f"Logged '{topic}': {stats['correct']}/{total} correct ({acc}%)."


def check_weak_topics() -> str:
    """Check the student's quiz history to see which topics are weak or strong."""
    report = get_weak_topics()
    if not report:
        return "No quiz history yet. Ask for a quiz first!"

    lines = []
    for item in report:
        status = "WEAK" if item["is_weak"] else "OK"
        lines.append(
            f"[{status}] {item['topic']}: {item['accuracy']}% "
            f"({item['correct']} right, {item['wrong']} wrong)"
        )
    return "\n".join(lines)


def get_client():
    """Create and return a Gemini API client if the API key is set."""
    load_dotenv(override=True)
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
            "[!] **API Key missing!** Please create a `.env` file in your project folder "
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
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[
                    save_study_note,
                    list_saved_notes,
                    search_my_notes,
                    fetch_study_material,
                    log_quiz_answer,
                    check_weak_topics,
                ],
                temperature=0.7,
            ),
        )
        return response.text
    except Exception as exc:
        return f"[!] **Error talking to Gemini:** `{exc}`"
