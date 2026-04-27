import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import uuid

# -----------------------------
# Load API Key
# -----------------------------
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(page_title="Assist AI", layout="wide")

# -----------------------------
# Dark UI Styling
# -----------------------------
st.markdown("""
<style>

.stApp{
background-color:#0f1117;
color:white;
}

section[data-testid="stSidebar"]{
background:#161a23;
border-right:1px solid #2a2f3a;
}

.chat-title{
font-size:40px;
font-weight:bold;
margin-bottom:20px;
}

.stButton button{
width:100%;
border-radius:10px;
background:#1e2230;
color:white;
border:1px solid #2a2f3a;
padding:8px;
}

.stButton button:hover{
background:#6c5ce7;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# Generate Short Title
# -----------------------------
def generate_title(text):
    words = text.split()
    title = " ".join(words[:4])

    if len(title) > 25:
        title = title[:25] + "..."

    return title.capitalize()

# -----------------------------
# Session State
# -----------------------------
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "chat_titles" not in st.session_state:
    st.session_state.chat_titles = {}

if "current_chat" not in st.session_state:
    chat_id = str(uuid.uuid4())
    st.session_state.current_chat = chat_id
    st.session_state.chats[chat_id] = []
    st.session_state.chat_titles[chat_id] = "New Chat"

# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:

    st.markdown("## 🤖 Assist AI")

    if st.button("➕ New Chat"):

        chat_id = str(uuid.uuid4())

        st.session_state.chats[chat_id] = []
        st.session_state.chat_titles[chat_id] = "New Chat"
        st.session_state.current_chat = chat_id

        st.rerun()

    st.divider()

    # HISTORY SECTION
    st.markdown("### History")

    for chat_id, title in st.session_state.chat_titles.items():

        if st.button(title, key=chat_id):

            st.session_state.current_chat = chat_id
            st.rerun()

# -----------------------------
# Main Chat Area
# -----------------------------
current_chat = st.session_state.current_chat
messages = st.session_state.chats[current_chat]

st.markdown('<div class="chat-title">Assist AI</div>', unsafe_allow_html=True)

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# Chat Input
# -----------------------------
prompt = st.chat_input("Ask anything...")

if prompt:

    # Set title for first message
    if len(messages) == 0:
        st.session_state.chat_titles[current_chat] = generate_title(prompt)

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    reply = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()