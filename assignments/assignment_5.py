import os
import json
import urllib.parse
import requests
import streamlit as st
from google import genai
from gtts import gTTS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page Setup
st.set_page_config(page_title="AI Visual Novel", page_icon="📖", layout="centered")
st.title("📖 The AI Visual Novel Engine")

# --- Phase 1: Director's Cut (UI & Config) ---
st.sidebar.header("Story Settings")
genre = st.sidebar.selectbox(
    "Story Genre",
    ["Speculative Fiction", "Mystery", "Thriller & Horror", "Realism & Historical", "Action & Adventure"]
)

art_style = st.sidebar.selectbox(
    "Artistic Style",
    [
        "Photorealistic", "Anime", "Cartoon", "Oil Painting", "Watercolor", 
        "Sketch", "3D Render", "Pixel Art", "Cyberpunk", "Fantasy", "Sci-Fi"
    ]
)

@st.cache_resource
def get_ai_client():
    """Cache the Gemini client securely."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("GEMINI_API_KEY environment variable not found. Please set it in your .env file.")
        st.stop()
    return genai.Client(api_key=api_key)

client = get_ai_client()

def create_chat(selected_genre, selected_art_style):
    """Instantiate a chat session with strict JSON instruction formatting."""
    system_prompt = f"""
You are an interactive AI Visual Novel storyteller.
The story genre is '{selected_genre}' and visual aesthetics must follow '{selected_art_style}' style.

Requirements:
1. Always respond ONLY with a valid JSON object matching this schema:
{{
  "story_text": "2-3 engaging sentences advancing the story.",
  "image_prompt": "Detailed visual description of the scene in {selected_art_style} style.",
  "options": ["Choice 1", "Choice 2", "Choice 3"]
}}
2. Keep story_text immersive.
3. Keep options concise (3-7 words per choice).
4. Do NOT include markdown code blocks or explanations outside the JSON object.
"""
    return client.chats.create(
        model="gemini-3.1-flash-lite",
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json"
        )
    )

# --- State Management ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state or "selected_genre" not in st.session_state or "selected_art_style" not in st.session_state:
    st.session_state.selected_genre = genre
    st.session_state.selected_art_style = art_style
    st.session_state.chat = create_chat(genre, art_style)
    st.session_state.messages = []

# Reset chat if sidebar configurations change
if st.session_state.selected_genre != genre or st.session_state.selected_art_style != art_style:
    st.session_state.selected_genre = genre
    st.session_state.selected_art_style = art_style
    st.session_state.chat = create_chat(genre, art_style)
    st.session_state.messages = []
    st.rerun()

# --- Helper Functions (TTS & Image APIs with Try-Except) ---
def generate_tts_audio(text, index):
    """Generate TTS audio safely using gTTS."""
    try:
        os.makedirs("audio_cache", exist_ok=True)
        file_path = f"audio_cache/narration_{index}.mp3"
        tts = gTTS(text=text, lang="en")
        tts.save(file_path)
        return file_path
    except Exception:
        st.toast("Audio generation failed. Continuing without narration...", icon="⚠️")
        return None

def fetch_pollinations_image(prompt, index):
    """Fetch image safely from Pollinations API."""
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=576&seed=42"
        response = requests.get(url, timeout=16)
        
        if response.status_code == 200:
            os.makedirs("images_cache", exist_ok=True)
            file_path = f"images_cache/scene_{index}.png"
            with open(file_path, "wb") as f:
                f.write(response.content)
            return file_path
        else:
            st.toast("Image server is busy, skipping visual...", icon="🖼️")
            return None
    except Exception:
        st.toast("Image network request timed out, continuing story...", icon="⚠️")
        return None

def process_turn(user_input):
    """Sends user action to Gemini, parses structured JSON, and generates media."""
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
    
    try:
        if not user_input:
            response = st.session_state.chat.send_message("Begin the story and offer the first set of choices.")
        else:
            response = st.session_state.chat.send_message(user_input)
            
        parsed_data = json.loads(response.text)
    except Exception as e:
        st.error(f"Failed to parse story response from Gemini API: {e}")
        return

    story_text = parsed_data.get("story_text", "")
    image_prompt = parsed_data.get("image_prompt", "")
    options = parsed_data.get("options", [])
    
    turn_index = len(st.session_state.messages)
    
    image_path = fetch_pollinations_image(image_prompt, turn_index)
    audio_path = generate_tts_audio(story_text, turn_index)
    
    st.session_state.messages.append({
        "role": "assistant",
        "story_text": story_text,
        "image": image_path,
        "audio": audio_path,
        "options": options
    })

# Start story if state is clean
if len(st.session_state.messages) == 0:
    with st.spinner("Initializing story world..."):
        process_turn(None)

# --- Display Conversation History ---
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(f"**Action:** {msg['content']}")
    else:
        with st.chat_message("assistant"):
            st.markdown(msg["story_text"])
            
            if msg.get("image") and os.path.exists(msg["image"]):
                st.image(msg["image"], use_container_width=True)
                
            if msg.get("audio") and os.path.exists(msg["audio"]):
                st.audio(msg["audio"])

# --- Dynamic Choices & Custom User Input ---
if st.session_state.messages:
    last_message = st.session_state.messages[-1]
    if last_message["role"] == "assistant" and "options" in last_message:
        st.subheader("What will you do next?")
        
        # 1. Dynamic Buttons (Requirement for Phase 3)
        for option in last_message["options"]:
            if st.button(option, key=f"btn_{hash(option)}"):
                with st.spinner("Advancing story..."):
                    process_turn(option)
                st.rerun()

        st.write("---")
        
        # 2. Custom Text Input (Optional custom player action)
        custom_action = st.chat_input("Or type your own action here...")
        if custom_action:
            with st.spinner("Advancing story..."):
                process_turn(custom_action)
            st.rerun()

if st.sidebar.button("Restart Story"):
    st.session_state.messages = []
    st.session_state.chat = create_chat(genre, art_style)
    st.rerun()