import random
import requests
import streamlit as st

st.set_page_config(page_title="AI Image Studio Pro", page_icon="🎨", layout="centered")

st.title("🎨 The AI Image Studio Pro")
st.caption("Transform your words into breathtaking digital art using artificial intelligence.")

st.sidebar.header("⚙️ Design Controls")

art_style = st.sidebar.selectbox(
    "Artistic Style",
    [
        "Photorealistic",
        "Anime",
        "Cartoon",
        "Oil Painting",
        "Watercolor",
        "Sketch",
        "3D Render",
        "Pixel Art",
        "Cyberpunk",
        "Fantasy",
        "Sci-Fi",
    ],
)

lighting = st.sidebar.select_slider(
    "Lighting Mood",
    options=["Standard", "Cinematic", "Golden Hour", "Neon Glow", "Studio Light"],
    value="Standard",
)

st.sidebar.subheader("📐 Image Dimensions")
image_width = st.sidebar.slider("Width (Pixels)", min_value=256, max_value=1000, value=768, step=64)
image_height = st.sidebar.slider("Height (Pixels)", min_value=256, max_value=1000, value=768, step=64)

st.sidebar.markdown("---")
image_enhancer = st.sidebar.toggle("✨ Advanced Quality Boost", value=False)
seed_value = st.sidebar.number_input("Seed (For repeating same results)", min_value=0, max_value=99999, value=42)

user_prompt = st.text_area(
    "Describe your vision:", 
    placeholder="Describe what you want to see in detail... (e.g., A mystical fox sitting on top of a glowing crystal monument in an ancient forest)"
)

crazy_prompts = [
    "A Victorian-era submarine captain playing chess with a giant glowing octopus in a deep-sea library.",
    "A futuristic cyberpunk street food vendor in neo-Tokyo serving glowing neon noodles to a robot.",
    "An astronaut in a pristine white spacesuit riding a majestic white horse across the red deserts of Mars.",
    "A cozy medieval tavern where a tiny dragon is gently breathing fire to roast marshmallows for a group of mice.",
    "A surreal floating city made entirely of oversized, colorful musical instruments with waterfalls of liquid light.",
]

col1, col2 = st.columns(2)

with col1:
    if st.button("🚀 Generate Masterpiece", use_container_width=True, type="primary"):
        if user_prompt:
            with st.spinner("Creating your custom image..."):
                
                final_prompt = f"{user_prompt}, style: {art_style}"
                if lighting != "Standard":
                    final_prompt += f", {lighting} lighting"
                if image_enhancer:
                    final_prompt += ", masterpiece, 8k resolution, highly detailed, professional lighting, unreal engine 5 render"

                url = f"https://image.pollinations.ai/prompt/{final_prompt}?width={image_width}&height={image_height}&seed={seed_value}"

                response = requests.get(url)
                if response.status_code == 200:
                    st.success("🎨 Custom image completed!")
                    st.image(response.content, caption=final_prompt)
                    st.download_button(
                        label="💾 Save Image",
                        data=response.content,
                        file_name=f"{art_style}_image.png",
                        mime="image/png",
                        use_container_width=True,
                    )
                else:
                    st.error("Engine failed to respond. Please try again.")
        else:
            st.warning("Please type a description first!")

with col2:
    if st.button("🎲 Random Surprise", use_container_width=True):
        with st.spinner("Creating a surprise image..."):
            random_choice = random.choice(crazy_prompts)
            
            final_prompt = f"{random_choice}, style: {art_style}"
            if lighting != "Standard":
                final_prompt += f", {lighting} lighting"
                
            url = f"https://image.pollinations.ai/prompt/{final_prompt}?width={image_width}&height={image_height}&seed={seed_value}"

            response = requests.get(url)
            if response.status_code == 200:
                st.success("🎲 Surprise image completed!")
                st.image(response.content, caption=final_prompt)
                st.download_button(
                    label="💾 Save Surprise Image",
                    data=response.content,
                    file_name=f"{art_style}_random_image.png",
                    mime="image/png",
                    use_container_width=True,
                    key="download_random",
                )
            else:
                st.error("Engine failed to respond. Please try again.")