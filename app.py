import base64
import html
import uuid
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from agent.brain import ask_agent
from agent.chat_history import save_chat, get_grouped_chats, delete_chat
from agent.auth_pages import render_signin_page, render_signup_page
from agent.auth_manager import complete_google_oauth

# Configure the browser tab title and icon
st.set_page_config(
    page_title="My Study AI Agent",
    page_icon="🖥️",
    initial_sidebar_state="expanded",
)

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

/* Hide default Streamlit chrome & Deploy button */
header[data-testid="stHeader"] {
  background-color: #000000;
}
#MainMenu, footer, .stAppDeployButton, [data-testid="stAppDeployButton"] {
  display: none !important;
  visibility: hidden !important;
}

/* Top-right Profile dropdown button (replaces Deploy) */
div[data-testid="stPopover"] {
  position: fixed !important;
  top: 0.65rem !important;
  right: 1.5rem !important;
  z-index: 1000002 !important;
  width: auto !important;
}
div[data-testid="stPopover"] button {
  background-color: #000000 !important;
  color: #5BF06C !important;
  border: 1px solid #5BF06C !important;
  border-radius: 4px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 14px !important;
  font-weight: 400 !important;
  padding: 0.35rem 0.75rem !important;
}
div[data-testid="stPopover"] button p,
div[data-testid="stPopover"] button span:not([data-testid="stIconMaterial"]),
div[data-testid="stPopover"] button div {
  font-family: 'IBM Plex Mono', monospace !important;
  color: #5BF06C !important;
  font-size: 14px !important;
  font-weight: 400 !important;
}
div[data-testid="stPopover"] button:hover {
  background-color: #071A07 !important;
  border-color: #6FFF7B !important;
}
div[data-testid="stPopoverBody"] {
  background-color: #000000 !important;
  border: 1px solid #5BF06C !important;
  border-radius: 4px !important;
  padding: 0.4rem !important;
  min-width: 150px !important;
  width: 165px !important;
  max-width: 180px !important;
}
div[data-testid="stPopoverBody"] div[data-testid="stVerticalBlock"] {
  gap: 0.35rem !important;
}
div[data-testid="stPopoverBody"] .stButton > button {
  width: 100%;
  background-color: #000000 !important;
  color: #5BF06C !important;
  border: 1px solid #5BF06C !important;
  border-radius: 4px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 13px !important;
  padding: 0.35rem 0.6rem !important;
  text-align: left !important;
  justify-content: flex-start !important;
}
div[data-testid="stPopoverBody"] .stButton > button * {
  font-family: 'IBM Plex Mono', monospace !important;
  color: #5BF06C !important;
  font-size: 13px !important;
}
div[data-testid="stPopoverBody"] .stButton > button:hover {
  background-color: #071A07 !important;
  border-color: #6FFF7B !important;
}

/* Alert / warning / error messages in strict Black & Green retro theme */
div[data-testid="stAlert"] {
  background-color: #000000 !important;
  color: #5BF06C !important;
  border: 1px solid #5BF06C !important;
  border-radius: 2px !important;
}
div[data-testid="stAlert"] * {
  color: #5BF06C !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 13px !important;
}

/* Sidebar in strict Black & Green retro 90s theme */
section[data-testid="stSidebar"] {
  background-color: #000000 !important;
  border-right: 1px solid #5BF06C !important;
  color: #5BF06C !important;
}
section[data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]) {
  font-family: 'IBM Plex Mono', monospace !important;
  color: #5BF06C;
}
section[data-testid="stSidebar"] [data-testid="stIconMaterial"] {
  color: #5BF06C !important;
}
section[data-testid="stSidebar"] .stButton > button {
  width: 100%;
  background-color: #000000 !important;
  color: #5BF06C !important;
  border: 1px solid #5BF06C !important;
  border-radius: 4px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 14px !important;
  padding: 0.45rem 0.75rem !important;
  text-align: left !important;
  justify-content: flex-start !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
  background-color: #071A07 !important;
  border-color: #6FFF7B !important;
}
section[data-testid="stSidebar"] hr {
  border-color: #1E4223 !important;
  margin: 0.9rem 0 !important;
}
.history-heading {
  font-size: 13px;
  font-weight: 600;
  color: #5BF06C;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 0.5rem;
}
.history-group {
  font-size: 11px;
  color: #2E7D32;
  text-transform: uppercase;
  margin: 0.6rem 0 0.25rem 0;
}
.history-empty {
  font-size: 12px;
  color: #2E7D32;
}
/* Compact × delete button aligned next to each Chat History item */
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] {
  align-items: center !important;
  gap: 0.3rem !important;
}
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] > div:last-child button {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  min-height: 0 !important;
  text-align: center !important;
  justify-content: center !important;
  font-size: 15px !important;
  color: #5BF06C !important;
}
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] > div:last-child button:hover {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  color: #6FFF7B !important;
}

/* Terminal screen container */
.block-container {
  background-color: #000000;
  padding: 0rem 2rem 5rem 2rem !important;
  margin-top: 0rem;
  margin-bottom: 1.5rem;
  max-width: 900px;
}

/* Retro terminal title */
.crt-masthead {
  text-align: center;
  margin-top: -1.5rem;
  padding-bottom: 0.5rem;
  margin-bottom: 1rem;
}
.crt-title {
  font-family: 'Silkscreen', sans-serif !important;
  font-size: 38px;
  font-weight: 700;
  color: #5BF06C;
  letter-spacing: 1px;
  margin: 0;
}
.crt-logo {
  width: 840px;
  max-width: 100%;
  height: 325px;
  object-fit: cover;
  object-position: center;
  display: block;
  margin: 0 auto;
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
.user-bubble {
  background-color: #000000;
  border: 1px solid #5BF06C;
  border-radius: 4px;
  padding: 0.65rem 0.9rem;
  color: #5BF06C;
  font-size: 15px;
  line-height: 1.6;
  width: fit-content;
  max-width: 100%;
  white-space: pre-wrap;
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

/* Interactive black-and-green retro emoji character on the right of search bar */
#crt-emoji-buddy {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  min-width: 44px;
  background-color: #000000;
  border: 1px solid #5BF06C;
  color: #5BF06C;
  user-select: none;
  transition: transform 180ms ease, box-shadow 180ms ease;
}
#crt-emoji-buddy.is-smile svg {
  animation: buddy-breathe 2.6s ease-in-out infinite;
}
#crt-emoji-buddy.is-thinking {
  box-shadow: 0 0 8px rgba(91, 240, 108, 0.35);
}
#crt-emoji-buddy.is-thinking svg {
  animation: buddy-think 0.9s ease-in-out infinite;
}
@keyframes buddy-breathe {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-1.5px); }
}
@keyframes buddy-think {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  25% { transform: translateY(-2px) rotate(-4deg); }
  75% { transform: translateY(-1px) rotate(4deg); }
}
@keyframes dot-blink {
  0%, 20% { opacity: 0.2; }
  50% { opacity: 1; }
  100% { opacity: 0.2; }
}
#crt-emoji-buddy .think-dot-1 { animation: dot-blink 1s infinite 0s; }
#crt-emoji-buddy .think-dot-2 { animation: dot-blink 1s infinite 0.2s; }
#crt-emoji-buddy .think-dot-3 { animation: dot-blink 1s infinite 0.4s; }
</style>
"""
st.markdown(TERMINAL_CSS, unsafe_allow_html=True)

# Short-term chat memory & page routing state
if "page" not in st.session_state:
    st.session_state.page = "chat"
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "auth_notice" not in st.session_state:
    st.session_state.auth_notice = ""
if "chat_id" not in st.session_state:
    st.session_state.chat_id = str(uuid.uuid4())[:8]
if "messages" not in st.session_state:
    st.session_state.messages = []

# Handle Google OAuth callback (?code=...) if present in URL
if "code" in st.query_params:
    oauth_code = st.query_params["code"]
    ok, msg, email = complete_google_oauth(oauth_code)
    st.query_params.clear()
    if ok and email:
        st.session_state.current_user = email
    st.session_state.auth_notice = msg
    st.session_state.page = "chat"
    st.rerun()

# Top-right Profile dropdown (replaces Deploy in the top navigation bar)
profile_label = st.session_state.current_user if st.session_state.current_user else "Profile"
with st.popover(profile_label):
    if st.button("Sign Up", key="nav_signup", use_container_width=True):
        st.session_state.page = "signup"
        st.rerun()
    if st.button("Sign In", key="nav_signin", use_container_width=True):
        st.session_state.page = "signin"
        st.rerun()
    if st.button("Sign Out", key="nav_signout", use_container_width=True):
        if st.session_state.current_user:
            st.session_state.current_user = None
            st.session_state.auth_notice = "Signed out successfully."
        else:
            st.session_state.auth_notice = "You are not signed in."
        st.session_state.page = "chat"
        st.rerun()

# Retro terminal header with centered logo (shown on chat page)
if st.session_state.page == "chat":
    logo_path = Path(__file__).resolve().parent / "assets" / "logo.jpg"
    logo_b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii") if logo_path.exists() else ""
    st.markdown(
        f"""
        <div class="crt-masthead">
          <img src="data:image/jpeg;base64,{logo_b64}" alt="MAD Logo" class="crt-logo" />
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.auth_notice:
        st.markdown(
            f'<div style="border:1px solid #5BF06C; background:#000000; color:#5BF06C; '
            f'padding:0.55rem 0.85rem; margin-bottom:1rem; font-family:\'IBM Plex Mono\', monospace; font-size:13px;">'
            f'&gt; {st.session_state.auth_notice}</div>',
            unsafe_allow_html=True,
        )
        st.session_state.auth_notice = ""

# ---------------------------------------------------------------------------
# SIDEBAR: New Chat, Clear Chat, and Direct Chat History
# ---------------------------------------------------------------------------
with st.sidebar:
    if st.button("New Chat"):
        if st.session_state.messages:
            save_chat(st.session_state.chat_id, st.session_state.messages)
        st.session_state.chat_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.rerun()

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="history-heading">Chat History</div>', unsafe_allow_html=True)

    grouped_chats = get_grouped_chats()
    if not grouped_chats:
        st.markdown('<div class="history-empty">No previous chats yet.</div>', unsafe_allow_html=True)
    else:
        for group_label, chats in grouped_chats.items():
            st.markdown(f'<div class="history-group">{group_label}</div>', unsafe_allow_html=True)
            for chat in chats:
                is_active = chat["id"] == st.session_state.chat_id
                prefix = "> " if is_active else ""
                btn_label = f"{prefix}{chat['title']} · {chat.get('time', '')}"
                col_chat, col_del = st.columns([5, 1], gap="small", vertical_alignment="center")
                with col_chat:
                    if st.button(btn_label, key=f"hist_{chat['id']}", use_container_width=True):
                        st.session_state.chat_id = chat["id"]
                        st.session_state.messages = list(chat["messages"])
                        st.session_state.page = "chat"
                        st.rerun()
                with col_del:
                    if st.button("×", key=f"del_{chat['id']}", help="Delete chat", use_container_width=True):
                        delete_chat(chat["id"])
                        if is_active:
                            st.session_state.chat_id = str(uuid.uuid4())[:8]
                            st.session_state.messages = []
                        st.rerun()

# Route to Sign In / Sign Up pages, or show the main chat console
if st.session_state.page == "signin":
    render_signin_page()
elif st.session_state.page == "signup":
    render_signup_page()
else:
    # Display all previous messages in terminal format (YOU: / AGENT:)
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            safe_text = html.escape(msg["content"])
            st.markdown(
                f"""
                <div class="chat-turn">
                  <div class="chat-speaker">YOU:</div>
                  <div class="user-bubble">{safe_text}</div>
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

        # 2. Save both messages into short-term session memory and chat history
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.messages.append({"role": "assistant", "content": reply})
        save_chat(st.session_state.chat_id, st.session_state.messages)
        st.rerun()

# Mount the interactive black-and-green emoji character next to the search bar
EMOJI_SCRIPT = """
<script>
(function () {
  const doc = window.parent.document;

  const SMILE_SVG = `
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="Smiling">
      <rect x="2" y="2" width="24" height="24" rx="2" stroke="#5BF06C" stroke-width="1.8"/>
      <circle cx="9.5" cy="11" r="1.7" fill="#5BF06C"/>
      <circle cx="18.5" cy="11" r="1.7" fill="#5BF06C"/>
      <path d="M8.5 17C10.2 19.8 17.8 19.8 19.5 17" stroke="#5BF06C" stroke-width="1.8" stroke-linecap="round"/>
    </svg>`;

  const THINK_SVG = `
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="Thinking">
      <rect x="2" y="2" width="24" height="24" rx="2" stroke="#5BF06C" stroke-width="1.8"/>
      <path d="M7.5 10.5L11 11.5" stroke="#5BF06C" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="18.5" cy="10.2" r="1.6" fill="#5BF06C"/>
      <path d="M9.5 18H16.5" stroke="#5BF06C" stroke-width="1.8" stroke-linecap="round"/>
      <circle class="think-dot-1" cx="19" cy="17.5" r="1" fill="#5BF06C"/>
      <circle class="think-dot-2" cx="21.5" cy="17.5" r="1" fill="#5BF06C"/>
      <circle class="think-dot-3" cx="24" cy="17.5" r="1" fill="#5BF06C"/>
    </svg>`;

  function attachBuddy() {
    const chatInput = doc.querySelector('div[data-testid="stChatInput"]');
    if (!chatInput) return false;

    const parent = chatInput.parentElement;
    if (!parent) return false;

    // Make the search bar row a flex container so the buddy sits cleanly on the right
    parent.style.display = 'flex';
    parent.style.alignItems = 'center';
    parent.style.gap = '10px';
    chatInput.style.flex = '1';

    let buddy = doc.getElementById('crt-emoji-buddy');
    if (!buddy) {
      buddy = doc.createElement('div');
      buddy.id = 'crt-emoji-buddy';
      buddy.className = 'is-smile';
      buddy.title = 'Ready!';
      buddy.innerHTML = SMILE_SVG;
      parent.appendChild(buddy);
    }

    const textarea = chatInput.querySelector('textarea');
    const sendBtn = chatInput.querySelector('button');
    if (!textarea || textarea.dataset.emojiBound === '1') return true;
    textarea.dataset.emojiBound = '1';

    let stopTimer = null;

    function setSmile() {
      clearTimeout(stopTimer);
      buddy.classList.remove('is-thinking');
      buddy.classList.add('is-smile');
      buddy.title = 'Ready!';
      buddy.innerHTML = SMILE_SVG;
    }

    function setThinking() {
      if (!buddy.classList.contains('is-thinking')) {
        buddy.classList.remove('is-smile');
        buddy.classList.add('is-thinking');
        buddy.title = 'Thinking...';
        buddy.innerHTML = THINK_SVG;
      }
      clearTimeout(stopTimer);
      // Immediately return to smiling once typing pauses
      stopTimer = setTimeout(setSmile, 650);
    }

    textarea.addEventListener('input', function () {
      if (textarea.value.trim().length > 0) {
        setThinking();
      } else {
        setSmile();
      }
    });

    textarea.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        setSmile();
      }
    });

    if (sendBtn) {
      sendBtn.addEventListener('click', setSmile);
    }

    setSmile();
    return true;
  }

  // Retry briefly in case Streamlit is still mounting the chat input
  if (!attachBuddy()) {
    const timer = setInterval(function () {
      if (attachBuddy()) clearInterval(timer);
    }, 150);
  }
})();
</script>
"""
if st.session_state.page == "chat":
    components.html(EMOJI_SCRIPT, height=0)
