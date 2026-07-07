import streamlit as st
st.title("Mirai Internship landing page")
st.write("This is basic ui build using Streamlit")
# Take user input
user_message=st.text_input("what is your favourite  country ")
print(user_message)
if st.button('SUBMIT'):
    st.write("Your Favourite country is :",user_message)