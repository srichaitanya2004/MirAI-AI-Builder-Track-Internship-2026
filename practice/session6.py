import streamlit as st
import os 
from dotenv import load_dotenv
from google import genai
load_dotenv("../.env")
st.title("Ai chat with chat history")
@st.cache_resource
def get_ai_client():
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
client=get_ai_client()
if "messages" not in st.session_state:
    st.session_state.messages=[]
if "gemini_chat" not in st.session_state:
    st.session_state.gemini_chat=client.chats.create(model="gemini-3.1-flash-lite")
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
if user_message:=st.chat_input("Say something"):
    with st.chat_message("user"):
         st.write(user_message)
    st.session_state.messages.append({"role":"user","content":user_message})
    with st.spinner("Thinking..."):
        response=st.session_state.gemini_chat.send_message(user_message)
    with st.chat_message("AI"):
        st.write(response.text)
    st.session_state.messages.append({"role":"ai","content":response.text})
    output="CHAT HISTORY:"
    for msg in st.session_state.messages:
        output+=f"\n{msg["role"]}: {msg["content"]}\n"
    st.sidebar.download_button(label="Download text",data=output,file_name="your_chat.txt",mime="text/plain")
    
    
  