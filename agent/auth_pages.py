import streamlit as st
from agent.auth_manager import register_user, authenticate_user


def _auth_page_css():
    """Style form inputs and buttons on Sign In / Sign Up pages in Black & Green."""
    st.markdown(
        """
        <style>
        .auth-title {
          font-family: 'Silkscreen', sans-serif !important;
          font-size: 32px;
          font-weight: 700;
          color: #5BF06C;
          text-align: center;
          margin-bottom: 0.25rem;
        }
        .auth-sub {
          font-family: 'IBM Plex Mono', monospace;
          font-size: 13px;
          color: #2E7D32;
          text-align: center;
          margin-bottom: 1.5rem;
        }
        div[data-testid="stForm"] {
          background-color: #000000 !important;
          border: 1px solid #5BF06C !important;
          border-radius: 4px !important;
          padding: 1.5rem !important;
        }
        div[data-testid="stForm"] input {
          background-color: #000000 !important;
          color: #5BF06C !important;
          border: 1px solid #5BF06C !important;
          border-radius: 2px !important;
          font-family: 'IBM Plex Mono', monospace !important;
        }
        div[data-testid="stForm"] label p {
          color: #5BF06C !important;
          font-family: 'IBM Plex Mono', monospace !important;
        }
        div[data-testid="stForm"] button,
        .auth-nav .stButton > button {
          background-color: #000000 !important;
          color: #5BF06C !important;
          border: 1px solid #5BF06C !important;
          border-radius: 4px !important;
          font-family: 'IBM Plex Mono', monospace !important;
          font-weight: 600 !important;
        }
        div[data-testid="stForm"] button:hover,
        .auth-nav .stButton > button:hover {
          background-color: #071A07 !important;
          border-color: #6FFF7B !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_signin_page():
    """Render the dedicated Sign In page."""
    _auth_page_css()
    st.markdown('<div class="auth-title">SIGN IN</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-sub">ACCESS YOUR STUDY TERMINAL</div>', unsafe_allow_html=True)

    with st.form("signin_page_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In", use_container_width=True)

        if submitted:
            ok, msg = authenticate_user(username, password)
            if ok:
                st.session_state.current_user = username.strip().lower()
                st.session_state.auth_notice = msg
                st.session_state.page = "chat"
                st.rerun()
            else:
                st.markdown(
                    f'<div style="border:1px solid #5BF06C; background:#000000; color:#5BF06C; '
                    f'padding:0.55rem 0.85rem; margin-top:0.75rem; font-family:\'IBM Plex Mono\', monospace; font-size:13px;">'
                    f'&gt; {msg}</div>',
                    unsafe_allow_html=True,
                )

    st.markdown('<div class="auth-nav">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back to Chat", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()
    with col2:
        if st.button("Need an account? Sign Up", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_signup_page():
    """Render the dedicated Sign Up page."""
    _auth_page_css()
    st.markdown('<div class="auth-title">SIGN UP</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-sub">CREATE NEW TERMINAL ACCOUNT</div>', unsafe_allow_html=True)

    with st.form("signup_page_form"):
        username = st.text_input("Choose Username")
        password = st.text_input("Create Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Account", use_container_width=True)

        if submitted:
            ok, msg = register_user(username, password, confirm_password)
            if ok:
                st.session_state.current_user = username.strip().lower()
                st.session_state.auth_notice = msg
                st.session_state.page = "chat"
                st.rerun()
            else:
                st.markdown(
                    f'<div style="border:1px solid #5BF06C; background:#000000; color:#5BF06C; '
                    f'padding:0.55rem 0.85rem; margin-top:0.75rem; font-family:\'IBM Plex Mono\', monospace; font-size:13px;">'
                    f'&gt; {msg}</div>',
                    unsafe_allow_html=True,
                )

    st.markdown('<div class="auth-nav">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back to Chat", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()
    with col2:
        if st.button("Already registered? Sign In", use_container_width=True):
            st.session_state.page = "signin"
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
