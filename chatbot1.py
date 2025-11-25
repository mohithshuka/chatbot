# # streamlit_gemini_chat.py
# import os
# import streamlit as st
# import google.generativeai as genai

# # Configure API key (from env var)
# API_KEY = os.environ.get("GOOGLE_API_KEY")
# if not API_KEY:
#     st.error("Set env var GOOGLE_API_KEY before running this app.")
#     st.stop()

# genai.configure(api_key=API_KEY)

# # Choose model (adjust if you want another)
# MODEL_NAME = "gemini-2.5-flash"  # or "gemini-1.5-pro", etc.

# st.set_page_config(page_title="Chat bot", layout="wide")
# st.title("Chat bot")

# # Initialize chat in session_state (keeps history)
# if "chat_obj" not in st.session_state:
#     model = genai.GenerativeModel(MODEL_NAME)
#     st.session_state.chat_obj = model.start_chat()
#     st.session_state.history = []  # list of (role, text)

# # UI for user input
# with st.form(key="input_form", clear_on_submit=True):
#     user_msg = st.text_input("You:", "")
#     submit = st.form_submit_button("Send")

# if submit and user_msg:
#     try:
#         # Send message to same chat object (keeps conversation memory)
#         response = st.session_state.chat_obj.send_message(user_msg)
#         text = response.text if hasattr(response, "text") else str(response)
#     except Exception as e:
#         st.error(f"API error: {e}")
#         text = None

#     # Save history
#     st.session_state.history.append(("user", user_msg))
#     if text is not None:
#         st.session_state.history.append(("model", text))

# # Chat controls
# col1, col2 = st.columns([1, 3])
# with col1:
#     if st.button("Reset conversation"):
#         model = genai.GenerativeModel(MODEL_NAME)
#         st.session_state.chat_obj = model.start_chat()
#         st.session_state.history = []
#         st.experimental_rerun()

#     st.markdown("**Options**")
#     st.write("Model:", MODEL_NAME)

# with col2:
#     st.markdown("### Chat history")
#     # Show history (latest at bottom)
#     for role, message in st.session_state.history:
#         if role == "user":
#             st.markdown(f"**You:** {message}")
#         else:
#             st.markdown(f"**Gemini:** {message}")

# st.markdown("---")
# st.caption("Notes: This chat stays unlimited as long as the Streamlit process is running and you keep the session. API quotas still apply.")

import os
import streamlit as st
import google.generativeai as genai
import speech_recognition as sr

API_KEY = os.environ.get("GOOGLE_API_KEY")
genai.configure(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"

st.set_page_config(page_title="Voice / Text Chatbot", layout="wide")
st.title(" Voice / Text Chatbot")
st.caption("Created by Mohith Shuka")


# Initialize chat session
if "chat" not in st.session_state:
    model = genai.GenerativeModel(MODEL_NAME)
    st.session_state.chat = model.start_chat()
    st.session_state.history = []

# Voice to text function
def recognize_speech():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.write("🎙 Listening… speak now!")
        audio = r.listen(source)

        try:
            text = r.recognize_google(audio)
            st.success(f"Recognized: {text}")
            return text
        except Exception as e:
            st.error(f"Voice error: {e}")
            return None

# User input options
col1, col2 = st.columns([3, 1])

with col1:
    user_text = st.text_input("Type your message:")

with col2:
    if st.button("Speak"):
        user_text = recognize_speech()

# Send message
if user_text:
    response = st.session_state.chat.send_message(user_text)
    reply = response.text

    st.session_state.history.append(("You", user_text))
    st.session_state.history.append(("Gemini", reply))

# Chat history
st.write("### Chat History")
for role, message in st.session_state.history:
    if role == "You":
        st.markdown(f"**You:** {message}")
    else:
        st.markdown(f"** chatbot:** {message}")

# Reset button
if st.button("Reset Chat"):
    model = genai.GenerativeModel(MODEL_NAME)
    st.session_state.chat = model.start_chat()
    st.session_state.history = []
    st.experimental_rerun()
