import streamlit as st
st.title("Welcome to this Screen ")
st.write("Please fill in the details below and click 'Transmit' to send your message.")
user_name=st.text_input("Enter username:",placeholder="username")
user_message=st.text_input("Enter your message")
if st.button("Transmit"):
    total_length=len(user_message)
    token_count=total_length//4
    if user_name.strip() == "":
        st.error("Please enter your username")
    elif user_message.strip() =="":
        st.warning("Please enter your message")
    else:
        st.success(f"Transmission Successful! Greetings,\n{user_name}! We received your message: {user_message}")
        st.info(f"System Check: Your message will consume approximately {token_count} tokens from our context window")
st.write("Thank you for using our service. We value your input and will process your message accordingly.Copyright © 2026 Sri Chaitanya")