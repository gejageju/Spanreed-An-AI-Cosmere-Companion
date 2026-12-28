
import streamlit as st

from backend.answer_agent import ask_gemini

import os

if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

if "HF_TOKEN" in st.secrets:
    os.environ["HF_TOKEN"] = st.secrets["HF_TOKEN"]

from backend.answer_agent import ask_gemini
st.set_page_config(
    page_title="Span Reed",
    page_icon="✧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Session state ----------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------- Styling ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;500;600;700&family=Crimson+Pro:wght@400;500;600&display=swap');

:root {
    --navy: #171e2a;
    --sidebar: #202b38;
    --gold: #c5a66c;
    --gold-light: #e5ce9e;
    --parchment: #e9dfc7;
    --ink: #302c25;
    --muted: #a8a18f;
}

.stApp {
    background: var(--navy);
    color: var(--parchment);
    font-family: 'Crimson Pro', serif;
}

/* Hide default Streamlit decoration */
#MainMenu, footer {
    visibility: hidden;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--sidebar);
    border-right: 1px solid #806b48;
}

[data-testid="stSidebar"] h2 {
    font-family: 'Cinzel', serif;
    color: var(--gold-light);
    font-size: 21px;
}

[data-testid="stSidebar"] label {
    color: var(--parchment);
    font-family: 'Crimson Pro', serif;
    font-size: 17px;
}

[data-testid="stSidebar"] hr {
    border-color: #526071;
    margin: 25px 0;
}

/* Main heading */
.brand {
    font-family: 'Cinzel', serif;
    color: var(--gold-light);
    font-size: 42px;
    letter-spacing: 8px;
    text-align: center;
    margin-top: 35px;
}

.brand-subtitle {
    color: var(--muted);
    font-family: 'Cinzel', serif;
    font-size: 12px;
    letter-spacing: 3px;
    text-align: center;
    margin-top: 8px;
}

.ornament {
    text-align: center;
    color: var(--gold);
    font-size: 20px;
    margin: 22px 0;
}

/* Welcome letter */
.welcome {
    max-width: 850px;
    margin: 30px auto 35px auto;
    padding: 38px;
    background: var(--parchment);
    color: var(--ink);
    border: 1px solid var(--gold);
    border-radius: 3px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.25);
    text-align: center;
}

.welcome h2 {
    font-family: 'Cinzel', serif;
    color: #604b2e;
    font-size: 23px;
    font-weight: 500;
}

.welcome p {
    font-size: 19px;
    color: #514738;
    margin-bottom: 0;
}

/* Correspondence */
.message-user {
    max-width: 650px;
    margin: 20px 0 20px auto;
    padding: 18px 24px;
    background: #293647;
    border: 1px solid #9a8056;
    border-radius: 3px 3px 0 3px;
    color: #eee2c8;
    font-size: 19px;
}

.message-archive {
    max-width: 850px;
    margin: 20px auto 20px 0;
    padding: 25px 30px;
    background: var(--parchment);
    border-left: 4px solid var(--gold);
    border-radius: 2px;
    color: var(--ink);
    font-size: 19px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.15);
}

.message-label {
    font-family: 'Cinzel', serif;
    font-size: 11px;
    letter-spacing: 2px;
    color: #a68a57;
    margin-bottom: 12px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #92784e;
    background: #252c35;
    border-radius: 5px;
}

[data-testid="stChatInput"] textarea {
    color: var(--parchment);
    font-family: 'Crimson Pro', serif;
    font-size: 18px;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #aaa18e;
}

/* Select boxes */
[data-baseweb="select"] > div {
    background: #292e32;
    border: 1px solid #806b48;
}

/* Sidebar reading position */
.reading-position {
    background: #18212c;
    border-left: 2px solid var(--gold);
    padding: 15px;
    margin-top: 15px;
    color: var(--parchment);
    font-size: 16px;
}

</style>
""", unsafe_allow_html=True)


# ---------- Sidebar ----------

BOOKS = {
    "The Way of Kings": {
        "number": 1,
        "chapters": 75
    },
    "Words of Radiance": {
        "number": 2,
        "chapters": 89
    }
}

with st.sidebar:

    st.markdown("## ✧ THE ARCHIVES")
    st.markdown("---")

    book = st.selectbox(
        "Select your book",
        list(BOOKS.keys())
    )

    book_number = BOOKS[book]["number"]
    total_chapters = BOOKS[book]["chapters"]

    chapter = st.selectbox(
        "Your current chapter",
        options=list(range(0, total_chapters + 1)),
        index=1,
        format_func=lambda x: (
            "Prologue (0)" if x == 0
            else f"Chapter {x}"
        )
    )

    st.markdown("---")

    st.caption(
        "The archives shall reveal only "
        "what you have read."
    )

    st.markdown(
        f"""
        <div class="reading-position">
            <div style="color:#c5a66c;font-size:12px;
                        letter-spacing:2px;">
                READING POSITION
            </div>
            <div style="margin-top:8px;">
                {book}<br>
                Chapter {chapter}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------- Main heading ----------

st.markdown(
    '<div class="brand">SPAN REED</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="brand-subtitle">'
    'A CONNECTION ACROSS THE ARCHIVES'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="ornament">✧ ───────── ✧ ───────── ✧</div>',
    unsafe_allow_html=True
)


# ---------- Welcome screen ----------

if not st.session_state.messages:

    st.markdown("""
    <div class="welcome">
        <h2>✧ The spanreed is ready ✧</h2>
        <p>
            What would you like to know from the All Knowing Spren?
        </p>
    </div>
    """, unsafe_allow_html=True)


# ---------- Conversation history ----------

for message in st.session_state.messages:

    if message["role"] == "user":

        st.markdown(
            f"""
            <div class="message-user">
                <div class="message-label">YOUR CORRESPONDENCE</div>
                {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="message-archive">
                <div class="message-label">
                    ✧ MESSAGE FROM THE SPANREED
                </div>
                {message["content"]}
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------- Input and backend connection ----------

question = st.chat_input(
    "Write your message to the spanreed..."
)

if question:

    # Save the reader's message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    try:
        with st.spinner("The All Knowing Spren is writing..."):

            answer = ask_gemini(
                question=question,
                book=book_number,
                chapter_no=int(chapter)
            )

        # Save the archive's response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"The spanreed could not respond. Error: {e}"
        })

    # Refresh to display the new correspondence
    st.rerun()
