# Personal Study AI Agent (MIRA-84)

A personal AI study assistant built in Python + Streamlit with a classic 90s black-and-green retro terminal UI, designed for BTech Semester 6 (Mobile Application Development).

## Features
- **Retro Terminal Web UI**: Strictly black-and-green 90s console with an interactive typing-aware character.
- **Save & Organize Notes**: Paste or type notes in chat and automatically organize them by **Subject**, **Topic**, and **Date** (`data/notes.json`).
- **Note-Only Q&A (RAG)**: Searches your saved notes and answers strictly from them—never making up answers when a topic isn't in your notes.
- **Study Superpowers**: Generates topic summaries, exam revision sheets, flashcards, practice questions, and beginner-friendly explanations with real-life examples.
- **Quiz & Weak-Topic Tracker**: Quizzes you one question at a time from your notes and tracks topic accuracy in `data/progress.json`.

## Setup & Run
1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your Gemini API key:
   ```text
   GEMINI_API_KEY=your_api_key_here
   ```
3. Launch the web app:
   ```powershell
   streamlit run app.py
   ```
