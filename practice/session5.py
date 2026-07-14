import streamlit as st
import requests
st.title("The AI Image Studio")
user_prompt=st.text_input("Desribe your masterpiece")
st.sidebar.header("Generation Settings")
art_style=st.sidebar.selectbox("Select Art Style",["Photorealistic","Anime","Cartoon","Oil Painting",
        "Watercolor",
        "Sketch",
        "3D Render",
        "Pixel Art",
        "Cyberpunk",
        "Fantasy",
        "Sci-Fi",])
image_width=st.sidebar.slider("Image Width",min_value=0,max_value=1000,value=768)
image_height=st.sidebar.slider("Image Height ",min_value=0,max_value=1000,value=768)
if st.button("Generate Image"):
    if user_prompt:
        with st.spinner("Rendering the Image"):
            full_prompt=f"{user_prompt},make the art style:{art_style} with width:{image_width} and height: {image_height}"
            url=f"https://image.pollinations.ai/prompt/{full_prompt}"
            response=requests.get(url)
            if response.status_code==200:
                st.success("Image Generated")
                # st.write(response)
                #convert the binary into pixels or in an actual image
                st.image(response.content,caption=full_prompt)
                st.download_button(label="Download The Image",
                                    data=response.content,
                                    file_name="my_ai_image.png",
                                    mime="image/*")
                                  
            else:
                st.error("API is not working")
    else:
        st.warning("Pls describe the image")     
    