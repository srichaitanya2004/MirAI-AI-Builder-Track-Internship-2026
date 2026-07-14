import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

load_dotenv("../.env")

st.set_page_config(
    page_title="The Multiverse of Chatbots",
    page_icon="🤖"
)

st.title("🌌 The Multiverse of Chatbots")
st.caption("Talk to your favorite personalities powered by Gemini AI.")

st.sidebar.header("⚙️ Chat Settings")

personality = st.sidebar.selectbox(
    "Choose a Personality",
    [
        "🏏 Virat Kohli",
        "⚽ Messi",
        "💻 Expert Hacker",
        "😠 Angry Gautam Gambhir"
    ]
)

intensity = st.sidebar.slider(
    "Personality Intensity 🔥",
    min_value=1,
    max_value=10,
    value=5
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

s = st.session_state
if "messages" not in s:
    s.messages = []
    st.info("👋 Start a conversation by sending your first message!")

for message in s.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if user_message := st.chat_input("💬 Type your message..."):

    s.messages.append({"role": "user", "content": user_message})

    ai_instructions = (
        f"You are acting as {personality} with an intensity level of {intensity}. "
        f"Stay completely in character while responding.\n\n"
        f"User: {user_message}"
    )

    with st.spinner("✨ Thinking..."):
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=ai_instructions
        )

    s.messages.append({"role": "assistant", "content": response.text})

    with st.chat_message("assistant"):
        st.write(response.text)