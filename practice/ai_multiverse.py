import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
load_dotenv("../.env")
print(os.getenv("GEMINI_API_KEY"))
st.title("The Multiverse of Chatbots")
personality=st.selectbox("Whom do you want to talk to?",
                         ["Virat Kohli","Messi","An Expert Hacker","An Angry Gautam Gambhir"])
client=genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
user_message=st.text_input("Say Something:")
if st.button("Send"):
    if user_message:
        ai_instructions=f"Your are acting as {personality} .Respond to the message sent by the user staying completely in character {user_message}."
        with st.spinner("Connecting to the Multiverse"):
            response=client.models.generate_content(
                model="gemini-2.5-flash",
                contents=ai_instructions
            )
            st.success("Message received!")
            st.write(response.text)
    else:
        st.warning("Please enter a message to send.")