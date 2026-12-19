import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load secret variables (like GEMINI_API_KEY) from the .env file
load_dotenv()

# SYSTEM PROMPT: The "job description" and rules for our AI study buddy.
# The AI reads this before every conversation so it knows how to behave.
SYSTEM_PROMPT = """
You are a friendly, patient personal study assistant for a BTech Semester 6 student
studying Mobile Application Development.

Your rules:
1. Explain difficult concepts in simple, beginner-friendly language with real-life examples.
2. Keep answers clear, structured (use bullet points), and concise.
3. Encourage the student and check if they understood.
"""


def get_client():
    """Create and return a Gemini API client if the API key is set."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        return None
    return genai.Client(api_key=api_key)


def ask_agent(user_message: str, chat_history: list[dict]) -> str:
    """
    Send the conversation + new user message to Gemini and return the reply.

    chat_history is a list of dicts like:
    [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello!"}]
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
        # Gemini uses "model" instead of "assistant"
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=msg["content"])])
        )

    # Add the latest user message at the end
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
    )

    # Call the Gemini model with our System Prompt attached
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
        ),
    )
    return response.text
