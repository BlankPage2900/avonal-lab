import os

import streamlit as st
from blankpage_shared.accounts import edit_accounts, get_user_memory, load_memory, login_user, register_user


# ============================================================
# PAGE CONFIGURATION & CONSTANTS
# ============================================================

BRAND_NAME = "空白BlankPage"
WELCOME_SLOGAN = "一个平台，一片天空，一张白纸。"
BRAND_SLOGAN = (
    chr(0x300C) + chr(0x4E00) + chr(0x4E2A) + chr(0x54C1) + chr(0x724C)
    + chr(0xFF0C) + chr(0x4E00) + chr(0x7247) + chr(0x5929) + chr(0x7A7A)
    + chr(0xFF0C) + chr(0x4E00) + chr(0x5F20) + chr(0x767D) + chr(0x7EB8)
    + chr(0x3002) + chr(0x300D)
)

st.set_page_config(
    page_title=BRAND_NAME,
    layout="wide",
)

DATABASE_FILE = os.environ.get("FRANKE_ACCOUNT_DB", "memory_test.json")

# Configure the actual Frank repository URL here if needed.
# Example: GITHUB_REPO_URL = "https://github.com/your-account/your-repository"
GITHUB_REPO_URL = ""


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "page": "welcome",
    "messages": [],
    "user_id": None,
}

for key, default_value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = default_value


# ============================================================
# DATABASE
# ============================================================

database = load_memory(DATABASE_FILE)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --brand-white: #FFFFFF;
        --brand-sidebar: #F7F7F7;
        --brand-text: #222222;
        --brand-muted: #888888;
        --brand-border: #E5E5E5;
        --brand-ai: #F3F3F3;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"],
    [data-testid="stHeader"], [data-testid="stBottom"] {
        background: var(--brand-white) !important;
        color: var(--brand-text) !important;
    }
    [data-testid="stHeader"] {
        height: 0 !important; min-height: 0 !important;
        overflow: hidden !important; border: 0 !important;
    }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {
        background: var(--brand-sidebar) !important;
    }
    .block-container {
        max-width: 1040px;
        padding-top: 6rem !important;
        padding-bottom: 3rem !important;
    }
    .stApp.franke-chat-active .block-container {
        max-width: 1180px; padding-bottom: 8.5rem !important;
    }
    .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
    .stApp .stCaption, .stApp [data-testid="stMarkdownContainer"] {
        color: var(--brand-text) !important;
    }
    .stApp .stCaption, .brand-slogan { color: var(--brand-muted) !important; }

    .st-key-site_header {
        position: fixed; inset: 0 0 auto 0; z-index: 999;
        box-sizing: border-box; padding: 0.65rem 1.5rem;
        background: var(--brand-white) !important;
        border-bottom: 1px solid var(--brand-border);
    }
    .st-key-site_header [data-testid="stHorizontalBlock"] { align-items: center; }
    .brand-lockup { display: flex; flex-direction: column; gap: 0.08rem; }
    .brand-name {
        margin: 0; color: var(--brand-text); font-size: 1.32rem;
        font-weight: 700; line-height: 1.2; letter-spacing: 0.01em;
    }
    .brand-slogan { font-size: 0.78rem; line-height: 1.3; }
    .st-key-site_header .stButton > button,
    .st-key-site_header .stLinkButton > a {
        min-height: 2.35rem; padding: 0.35rem 0.85rem; white-space: nowrap;
    }

    .st-key-login_outer, .st-key-register_outer {
        box-sizing: border-box; width: 100%; margin: 1rem auto 0;
        padding: 2.25rem; background: var(--brand-white) !important;
        border: 1px solid var(--brand-border) !important;
        border-radius: 16px !important; box-shadow: none !important;
    }
    .st-key-login_outer, .st-key-register_outer { max-width: 520px; }
    .stApp .block-container:has(.st-key-welcome_outer) {
        max-width: none;
        padding: 0 clamp(1rem, 5vw, 4rem) !important;
    }
    .st-key-welcome_outer {
        box-sizing: border-box;
        min-height: 100vh;
        min-height: 100svh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: stretch;
        padding: clamp(2.5rem, 9vh, 6rem) 0;
        background: #fff;
    }
    .welcome-hero {
        text-align: center;
        font-family: system-ui, "Microsoft YaHei", "PingFang SC", sans-serif;
    }
    .stApp .welcome-hero h1 {
        margin: 0;
        padding: 0;
        color: #000 !important;
        font-family: inherit;
        font-size: clamp(1.5rem, 9vw, 7rem);
        font-weight: 720;
        line-height: 1.12;
        letter-spacing: -0.045em;
        white-space: nowrap;
    }
    .stApp .welcome-hero p {
        margin: clamp(1rem, 3.8vw, 2.25rem) 0 0;
        color: #000 !important;
        font-size: clamp(0.875rem, 2.1vw, 1.25rem);
        line-height: 1.6;
        letter-spacing: 0.04em;
    }
    .st-key-welcome_actions {
        width: min(100%, 19rem) !important;
        margin: clamp(1.75rem, 5vw, 3.5rem) auto 0;
    }
    .st-key-welcome_actions [data-testid="stHorizontalBlock"] {
        gap: 0.75rem;
    }
    .st-key-welcome_actions .stButton > button {
        border: 1px solid #000 !important;
        border-radius: 0 !important;
        background: #fff !important;
    }
    .st-key-welcome_actions .stButton > button p {
        color: #000 !important;
    }
    .st-key-welcome_actions .stButton > button:hover {
        background: #000 !important;
    }
    .st-key-welcome_actions .stButton > button:hover p {
        color: #fff !important;
    }
    .st-key-welcome_actions .stButton > button:focus-visible {
        outline: 2px solid #000;
        outline-offset: 3px;
    }
    [data-testid="stForm"] {
        background: transparent !important; border: 0 !important;
        padding: 0 !important; margin: 0 !important;
    }

    .stTextInput > div > div > input, .stNumberInput > div > div > input,
    .stTextArea textarea {
        background: var(--brand-white) !important; color: var(--brand-text) !important;
        -webkit-text-fill-color: var(--brand-text) !important;
        border: 1px solid var(--brand-border) !important; border-radius: 10px !important;
    }
    .stTextInput input::placeholder, .stNumberInput input::placeholder,
    .stTextArea textarea::placeholder { color: var(--brand-muted) !important; opacity: 1; }

    .stButton > button, .stFormSubmitButton > button, .stLinkButton > a {
        min-height: 44px; border-radius: 10px !important; font-weight: 600 !important;
        opacity: 1 !important; background: var(--brand-text) !important;
        color: var(--brand-white) !important; border: 1px solid var(--brand-text) !important;
    }
    .stButton > button p, .stFormSubmitButton > button p,
    .stLinkButton > a p, .stButton > button span,
    .stFormSubmitButton > button span, .stLinkButton > a span {
        color: var(--brand-white) !important;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover,
    .stLinkButton > a:hover, .stButton > button:focus-visible,
    .stFormSubmitButton > button:focus-visible, .stLinkButton > a:focus-visible {
        background: #444444 !important; border-color: #444444 !important;
        color: var(--brand-white) !important;
    }
    .stButton > button[kind="secondary"],
    .stFormSubmitButton > button[kind="secondary"],
    [data-testid="stBaseButton-secondary"] {
        background: var(--brand-white) !important; color: var(--brand-text) !important;
        border: 1px solid var(--brand-border) !important;
    }
    .stButton > button[kind="secondary"] p,
    .stFormSubmitButton > button[kind="secondary"] p,
    [data-testid="stBaseButton-secondary"] p { color: var(--brand-text) !important; }
    .stButton > button:disabled, .stLinkButton > a[aria-disabled="true"] {
        background: #F3F3F3 !important; border-color: var(--brand-border) !important;
        color: var(--brand-muted) !important;
    }

    .franke-empty-chat {
        margin: 1.5rem auto; padding: 1.4rem 1.5rem; max-width: 820px;
        background: var(--brand-ai) !important;
        border: 1px solid var(--brand-border) !important; border-radius: 16px;
    }
    [class*="st-key-message_"] { width: 100%; }
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"],
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] {
        box-sizing: border-box; padding: 0.85rem 1.1rem !important;
        margin-bottom: 0.85rem !important; border-radius: 16px !important;
        max-width: 78%;
    }
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"] {
        margin-right: auto !important; background: var(--brand-ai) !important;
        border: 1px solid var(--brand-border) !important;
    }
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] {
        margin-left: auto !important; background: var(--brand-text) !important;
        border: 1px solid var(--brand-text) !important;
    }
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"] p,
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"] li,
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"] span,
    [class*="st-key-message_assistant_"] [data-testid="stChatMessage"] code {
        color: var(--brand-text) !important;
    }
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] p,
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] li,
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] span,
    [class*="st-key-message_user_"] [data-testid="stChatMessage"] code {
        color: var(--brand-white) !important;
    }
    [data-testid="stChatMessageAvatar"] { display: none !important; }

    .st-key-message_composer {
        position: fixed; inset: auto 0 0 0; z-index: 998; box-sizing: border-box;
        padding: 0.7rem max(1.5rem, calc((100vw - 1050px) / 2)) 0.9rem;
        background: var(--brand-white) !important; border-top: 1px solid var(--brand-border);
    }
    .st-key-message_composer [data-testid="stForm"] {
        width: 100%; padding: 0.55rem 0.65rem 0.25rem !important;
        background: var(--brand-white) !important; border: 1px solid var(--brand-border) !important;
        border-radius: 14px !important;
    }
    .st-key-message_composer [data-testid="stHorizontalBlock"] {
        align-items: center; gap: 0.55rem;
    }
    .st-key-message_composer .stTextInput > div > div > input,
    .st-key-message_composer [data-baseweb="select"] > div {
        min-height: 2.8rem; border-radius: 9px !important;
    }
    .st-key-message_composer [data-baseweb="select"] > div {
        background: var(--brand-white) !important; color: var(--brand-text) !important;
        border-color: var(--brand-border) !important;
    }
    [data-baseweb="popover"] ul, [data-baseweb="popover"] li {
        background: var(--brand-white) !important; color: var(--brand-text) !important;
    }
    [data-baseweb="popover"] li:hover { background: var(--brand-ai) !important; }
    .st-key-message_composer .stFormSubmitButton > button {
        min-height: 2.8rem; min-width: 5rem; border-radius: 9px !important;
    }
    .stAlert { border-radius: 12px !important; }

    @media (max-width: 700px) {
        .block-container { padding: 6rem 1rem 2rem !important; }
        .stApp.franke-chat-active .block-container { padding-bottom: 13rem !important; }
        .st-key-site_header { padding: 0.55rem 0.85rem; }
        .brand-name { font-size: 1.15rem; }
        .brand-slogan { font-size: 0.72rem; }
        .st-key-login_outer, .st-key-register_outer {
            padding: 1.25rem; margin-top: 0.5rem;
        }
        [class*="st-key-message_assistant_"] [data-testid="stChatMessage"],
        [class*="st-key-message_user_"] [data-testid="stChatMessage"] {
            max-width: 94%; padding: 0.75rem 0.9rem !important;
        }
        .st-key-message_composer { padding: 0.55rem 0.75rem 0.75rem; }
        .st-key-message_composer [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
        .st-key-message_composer [data-testid="column"] {
            flex: 1 1 100% !important; min-width: 100% !important;
        }
        .st-key-message_composer .stFormSubmitButton > button { width: 100%; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# HEADER & MESSAGE RENDERERS
# ============================================================

def render_header(show_chat_actions=False):
    """Render the text-only 空白BlankPage brand header across all pages."""

    with st.container(key="site_header"):
        if show_chat_actions:
            brand_col, spacer_col, github_col, logout_col = st.columns(
                [5.0, 2.5, 1.2, 1.3], vertical_alignment="center"
            )
        else:
            brand_col, spacer_col = st.columns([4.0, 8.0], vertical_alignment="center")

        with brand_col:
            st.markdown(
                "<div class='brand-lockup'>"
                f"<div class='brand-name'>{BRAND_NAME}</div>"
                f"<div class='brand-slogan'>{BRAND_SLOGAN}</div>"
                "</div>",
                unsafe_allow_html=True,
            )

        with spacer_col:
            st.empty()

        if show_chat_actions:
            with github_col:
                if GITHUB_REPO_URL.startswith("https://"):
                    st.link_button("GitHub", GITHUB_REPO_URL, use_container_width=True)
                else:
                    st.button(
                        "GitHub", disabled=True, use_container_width=True,
                        key="header_github_disabled",
                        help="Set GITHUB_REPO_URL at the top of web_app.py to enable the repository link.",
                    )

            with logout_col:
                if st.button("Logout", use_container_width=True, key="header_logout"):
                    st.session_state.user_id = None
                    st.session_state.messages = []
                    st.session_state.page = "welcome"
                    st.rerun()


def render_message(message, index):
    """Render a text-only conversation message without character artwork."""

    role = message.get("role", "assistant")
    content = message.get("content", "")

    if role not in {"user", "assistant"}:
        role = "assistant"

    container_key = f"message_{role}_{index}"
    with st.container(key=container_key):
        with st.chat_message(role):
            st.markdown(content)


# ============================================================
# SYNC BODY CLASS FOR PAGE-SPECIFIC LAYOUT
# ============================================================

if st.session_state.page == "chat":
    st.markdown(
        """
        <script>
        (function() {
            const appEl = window.parent.document.querySelector('.stApp') || document.querySelector('.stApp');
            if (appEl) {
                appEl.classList.add('franke-chat-active');
            }
        })();
        </script>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <script>
        (function() {
            const appEl = window.parent.document.querySelector('.stApp') || document.querySelector('.stApp');
            if (appEl) {
                appEl.classList.remove('franke-chat-active');
            }
        })();
        </script>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# SHARED HEADER
# ============================================================

if st.session_state.page != "welcome":
    render_header(show_chat_actions=(st.session_state.page == "chat"))


# ============================================================
# WELCOME PAGE
# ============================================================

if st.session_state.page == "welcome":

    with st.container(key="welcome_outer"):
        st.markdown(
            "<section class='welcome-hero' aria-labelledby='welcome-brand'>"
            f"<h1 id='welcome-brand'>{BRAND_NAME}</h1>"
            f"<p lang='zh-Hans'>{WELCOME_SLOGAN}</p>"
            "</section>",
            unsafe_allow_html=True,
        )
        with st.container(key="welcome_actions"):
            login, register = st.columns(2)
            if login.button(
                "Login",
                type="primary",
                use_container_width=True,
                key="welcome_login",
            ):
                st.session_state.page = "login"
                st.rerun()

            if register.button(
                "Register",
                type="secondary",
                use_container_width=True,
                key="welcome_register",
            ):
                st.session_state.page = "register"
                st.rerun()


# ============================================================
# LOGIN PAGE
# ============================================================

elif st.session_state.page == "login":

    with st.container(key="login_outer"):
        st.title("Login")
        st.caption("Welcome back to Frank.")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            user_id = login_user(
                database,
                username.strip(),
                password,
            )

            if user_id:
                st.session_state.user_id = user_id
                st.session_state.messages = []
                st.session_state.page = "chat"
                st.rerun()
            else:
                st.error("Incorrect username or password.")

        if st.button("← Back", use_container_width=True, key="login_back"):
            st.session_state.page = "welcome"
            st.rerun()


# ============================================================
# REGISTER PAGE
# ============================================================

elif st.session_state.page == "register":

    with st.container(key="register_outer"):
        st.title("Create your account")
        st.caption("Start your learning journey.")

        with st.form("register_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", use_container_width=True)

        if submitted:
            clean_username = username.strip()

            if not clean_username or not password or not confirm_password:
                st.error("Please fill in all fields.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                with edit_accounts(DATABASE_FILE) as accounts:
                    user_id = register_user(accounts, clean_username, password)

                if user_id:
                    st.session_state.user_id = user_id
                    st.session_state.messages = []
                    st.session_state.page = "chat"
                    st.rerun()
                else:
                    st.error("Username may already be taken.")

        if st.button("← Back", use_container_width=True, key="register_back"):
            st.session_state.page = "welcome"
            st.rerun()


# ============================================================
# CHAT PAGE
# ============================================================

elif st.session_state.page == "chat":

    user_id = st.session_state.user_id
    memory = get_user_memory(database, user_id)

    if memory is None:
        st.error("Account not found. Please log in again.")
        st.session_state.user_id = None
        st.session_state.messages = []
        st.session_state.page = "welcome"
        st.rerun()

    if st.button(
        "Open Engineering Mode",
        key="open_engineering_mode",
    ):
        st.session_state.page = "engineering_mode"
        st.rerun()

    from learning_ui import render_frank

    render_frank(user_id, DATABASE_FILE, render_message)


# ============================================================
# ENGINEERING MODE
# ============================================================

elif st.session_state.page == "engineering_mode":
    from engineering_mode import render_engineering_mode

    user_id = st.session_state.user_id
    memory = get_user_memory(database, user_id) if user_id else None

    if memory is None:
        st.error("Please log in to use Engineering Mode.")
        st.session_state.user_id = None
        st.session_state.page = "welcome"
        st.rerun()

    render_engineering_mode(user_id)
        
