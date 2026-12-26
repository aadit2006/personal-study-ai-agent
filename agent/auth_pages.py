import streamlit as st
from agent.auth_manager import register_user, authenticate_user, get_google_auth_url


def _retro_notice(message: str):
    """Render a black-and-green retro terminal notice box."""
    st.markdown(
        f'<div style="border:1px solid #5BF06C; background:#000000; color:#5BF06C; '
        f'padding:0.55rem 0.85rem; margin-top:0.75rem; margin-bottom:0.75rem; '
        f'font-family:\'IBM Plex Mono\', monospace; font-size:13px;">'
        f'&gt; {message}</div>',
        unsafe_allow_html=True,
    )


def _auth_page_css():
    """Style all inputs, containers, and buttons on Sign In / Sign Up pages in Black & Green."""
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
        /* Retro bordered panel around the auth inputs */
        div[data-testid="stVerticalBlockBorderWrapper"] {
          background-color: #000000 !important;
          border: 1px solid #5BF06C !important;
          border-radius: 4px !important;
          padding: 1.25rem !important;
          margin-bottom: 0.9rem !important;
        }
        /* Clean Black & Green text inputs (hide Streamlit's built-in gray eye button) */
        div[data-testid="stTextInput"] label p {
          color: #5BF06C !important;
          font-family: 'IBM Plex Mono', monospace !important;
          font-size: 14px !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stTextInput"] div[data-testid="stTextInputRootElement"],
        div[data-testid="stMainBlockContainer"] div[data-testid="stTextInput"] div[data-baseweb="input"] {
          background-color: #000000 !important;
          border: 1px solid #5BF06C !important;
          border-color: #5BF06C !important;
          border-radius: 4px !important;
          box-shadow: none !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stTextInput"] div[data-testid="stTextInputRootElement"]:focus-within,
        div[data-testid="stMainBlockContainer"] div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
          border: 1px solid #6FFF7B !important;
          border-color: #6FFF7B !important;
          box-shadow: 0 0 0 1px #6FFF7B !important;
        }
        div[data-testid="stMainBlockContainer"] div[data-testid="stTextInput"] div[data-baseweb="base-input"] {
          background-color: #000000 !important;
          border: none !important;
          box-shadow: none !important;
        }
        div[data-testid="stTextInput"] input {
          background-color: #000000 !important;
          color: #5BF06C !important;
          border: none !important;
          box-shadow: none !important;
          font-family: 'IBM Plex Mono', monospace !important;
          font-size: 14px !important;
        }
        div[data-testid="stTextInput"] button {
          display: none !important;
        }
        /* Consistent Black & Green styling for ALL buttons on auth pages */
        div[data-testid="stMainBlockContainer"] .stButton > button {
          width: 100% !important;
          background-color: #000000 !important;
          color: #5BF06C !important;
          border: 1px solid #5BF06C !important;
          border-radius: 4px !important;
          font-family: 'IBM Plex Mono', monospace !important;
          font-size: 14px !important;
          font-weight: 400 !important;
          padding: 0.48rem 0.75rem !important;
          transition: background-color 80ms linear, border-color 80ms linear !important;
        }
        div[data-testid="stMainBlockContainer"] .stButton > button p,
        div[data-testid="stMainBlockContainer"] .stButton > button span:not([data-testid="stIconMaterial"]) {
          font-family: 'IBM Plex Mono', monospace !important;
          color: #5BF06C !important;
          font-size: 14px !important;
          font-weight: 400 !important;
        }
        div[data-testid="stMainBlockContainer"] .stButton > button:hover {
          background-color: #071A07 !important;
          border-color: #6FFF7B !important;
        }
        /* Styled anchor button for Google OAuth redirect */
        a.retro-oauth-btn {
          display: block;
          width: 100%;
          box-sizing: border-box;
          text-align: center;
          text-decoration: none !important;
          background-color: #000000;
          color: #5BF06C !important;
          border: 1px solid #5BF06C;
          border-radius: 4px;
          font-family: 'IBM Plex Mono', monospace;
          font-size: 14px;
          font-weight: 400;
          padding: 0.5rem 0.75rem;
          margin-bottom: 0.75rem;
          transition: background-color 80ms linear, border-color 80ms linear;
        }
        a.retro-oauth-btn:hover {
          background-color: #071A07;
          border-color: #6FFF7B;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _password_field_with_toggle(label: str, input_key: str, toggle_key: str) -> str:
    """Render a password input with a retro Black & Green SHOW/HIDE button aligned beside it."""
    if toggle_key not in st.session_state:
        st.session_state[toggle_key] = False

    col_pw, col_btn = st.columns([5, 1], gap="small", vertical_alignment="bottom")
    with col_pw:
        pw_type = "default" if st.session_state[toggle_key] else "password"
        value = st.text_input(label, type=pw_type, key=input_key)
    with col_btn:
        btn_label = "HIDE" if st.session_state[toggle_key] else "SHOW"
        if st.button(btn_label, key=f"btn_{toggle_key}", use_container_width=True):
            st.session_state[toggle_key] = not st.session_state[toggle_key]
            st.rerun()
    return value


def _render_google_button(label: str, key: str):
    """Render Google Sign In / Sign Up button in strict Black & Green retro style."""
    auth_url = get_google_auth_url()
    if auth_url:
        st.markdown(
            f'<a class="retro-oauth-btn" href="{auth_url}" target="_self">{label}</a>',
            unsafe_allow_html=True,
        )
    else:
        if st.button(label, key=key, use_container_width=True):
            _retro_notice(
                "Google OAuth needs GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env to connect."
            )


def render_signin_page():
    """Render the dedicated Sign In page."""
    _auth_page_css()
    st.markdown('<div class="auth-title">SIGN IN</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-sub">ACCESS YOUR STUDY TERMINAL</div>', unsafe_allow_html=True)

    error_msg = ""
    with st.container(border=True):
        username = st.text_input("Username", key="signin_username")
        password = _password_field_with_toggle("Password", "signin_password", "signin_show_pw")

        if st.button("Sign In", key="signin_submit", use_container_width=True):
            ok, msg = authenticate_user(username, password)
            if ok:
                st.session_state.current_user = username.strip().lower()
                st.session_state.auth_notice = msg
                st.session_state.page = "chat"
                st.rerun()
            else:
                error_msg = msg

    if error_msg:
        _retro_notice(error_msg)

    _render_google_button("Sign In with Google", key="google_signin_btn")

    col1, col2 = st.columns(2, gap="small")
    with col1:
        if st.button("← Back to Chat", key="signin_back", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()
    with col2:
        if st.button("Need an Account? Sign Up", key="go_signup", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()


def render_signup_page():
    """Render the dedicated Sign Up page."""
    _auth_page_css()
    st.markdown('<div class="auth-title">SIGN UP</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-sub">CREATE NEW TERMINAL ACCOUNT</div>', unsafe_allow_html=True)

    error_msg = ""
    with st.container(border=True):
        username = st.text_input("Choose Username", key="signup_username")
        password = _password_field_with_toggle("Create Password", "signup_password", "signup_show_pw")
        confirm_password = _password_field_with_toggle(
            "Confirm Password", "signup_confirm_pw", "signup_show_confirm_pw"
        )

        if st.button("Create Account", key="signup_submit", use_container_width=True):
            ok, msg = register_user(username, password, confirm_password)
            if ok:
                st.session_state.current_user = username.strip().lower()
                st.session_state.auth_notice = msg
                st.session_state.page = "chat"
                st.rerun()
            else:
                error_msg = msg

    if error_msg:
        _retro_notice(error_msg)

    _render_google_button("Sign Up with Google", key="google_signup_btn")

    col1, col2 = st.columns(2, gap="small")
    with col1:
        if st.button("← Back to Chat", key="signup_back", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()
    with col2:
        if st.button("Already Registered? Sign In", key="go_signin", use_container_width=True):
            st.session_state.page = "signin"
            st.rerun()
