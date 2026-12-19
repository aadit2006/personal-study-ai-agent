import streamlit as st
from agent.brain import ask_agent

# Configure the browser tab title and icon
st.set_page_config(page_title="My Study AI Agent", page_icon="🖥️")

# ---------------------------------------------------------------------------
# CLASSIC 90s RETRO TERMINAL THEME (Strictly Black & Green only)
# ---------------------------------------------------------------------------
TERMINAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Silkscreen:wght@400;700&family=IBM+Plex+Mono:wght@400;600&display=swap');

/* Pure black background, phosphor green text */
.stApp {
  background-color: #000000;
  color: #5BF06C;
  font-family: 'IBM Plex Mono', monospace;
}

/* Hide default Streamlit chrome */
header[data-testid="stHeader"] {
  background-color: #000000;
}
#MainMenu, footer { visibility: hidden; }

/* Terminal screen container */
.block-container {
  background-color: #000000;
  border: 2px solid #5BF06C;
  padding: 2rem 2rem 5rem 2rem !important;
  margin-top: 1.5rem;
  margin-bottom: 1.5rem;
  max-width: 900px;
}

/* Retro terminal title */
.crt-masthead {
  text-align: center;
  border-bottom: 1px solid #1E4223;
  padding-bottom: 1rem;
  margin-bottom: 1.5rem;
}
.crt-title {
  font-family: 'Silkscreen', sans-serif !important;
  font-size: 38px;
  font-weight: 700;
  color: #5BF06C;
  letter-spacing: 1px;
  margin: 0;
}
.crt-subtitle {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 14px;
  color: #5BF06C;
  margin-top: 0.4rem;
}

/* Terminal conversation rows */
.chat-turn {
  display: grid;
  grid-template-columns: 64px 1fr;
  gap: 0.6rem;
  margin-bottom: 1rem;
  align-items: baseline;
}
.chat-speaker {
  font-weight: 600;
  font-size: 13px;
  color: #5BF06C;
  text-transform: uppercase;
}
.chat-body {
  color: #5BF06C;
  font-size: 15px;
  line-height: 1.6;
}

/* Ensure markdown text inside AI replies stays green on black */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown code {
  color: #5BF06C !important;
  font-family: 'IBM Plex Mono', monospace !important;
}
.stMarkdown pre {
  background-color: #051405 !important;
  border: 1px solid #1E4223 !important;
}

/* Bottom terminal input box - clean flat black & green without inner highlight */
div[data-testid="stBottom"],
div[data-testid="stBottom"] > div {
  background-color: #000000 !important;
}
div[data-testid="stChatInput"] {
  background-color: #000000 !important;
  border: 1px solid #5BF06C !important;
  border-radius: 0px !important;
  box-shadow: none !important;
}
div[data-testid="stChatInput"] > div {
  background-color: #000000 !important;
  border: none !important;
  box-shadow: none !important;
}
div[data-testid="stChatInput"] textarea {
  color: #5BF06C !important;
  background-color: #000000 !important;
  font-family: 'IBM Plex Mono', monospace !important;
  box-shadow: none !important;
  outline: none !important;
}
div[data-testid="stChatInput"] textarea::placeholder {
  color: #2E7D32 !important;
}
div[data-testid="stChatInput"] button {
  color: #5BF06C !important;
  background-color: transparent !important;
}
</style>
"""
st.markdown(TERMINAL_CSS, unsafe_allow_html=True)

# Retro terminal header (same title/caption as Step 1 MVP)
st.markdown(
    """
    <div class="crt-masthead">
      <h1 class="crt-title">PERSONAL STUDY AGENT</h1>
      <div class="crt-subtitle">BTech Sem 6 // Mobile Application Development</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Short-term chat memory: keeps our conversation alive while the tab is open
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display all previous messages in terminal format (YOU: / AGENT:)
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(
            f"""
            <div class="chat-turn">
              <div class="chat-speaker">YOU:</div>
              <div class="chat-body">{msg["content"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        col_label, col_body = st.columns([1, 10])
        with col_label:
            st.markdown('<div class="chat-speaker">AGENT:</div>', unsafe_allow_html=True)
        with col_body:
            st.markdown(msg["content"])

# Chat input box at the bottom of the page
if user_input := st.chat_input("Ask me anything"):
    # 1. Get the AI's reply using past messages as context
    with st.spinner("THINKING..."):
        reply = ask_agent(user_input, st.session_state.messages)

    # 2. Save both messages into short-term session memory and refresh
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
