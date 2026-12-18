import asyncio

import streamlit as st
from dotenv import load_dotenv
from llama_index.llms.google_genai import GoogleGenAI

from chatbot import VoyageAI

st.set_page_config(
    page_title="VoyageAI",
    page_icon="✈️",
    layout="wide"
)

load_dotenv()

# ---------------------------
# Initialize chatbot once
# ---------------------------

if "bot" not in st.session_state:

    llm = GoogleGenAI(
        model="gemini-3.6-flash"
    )

    st.session_state.bot = VoyageAI(llm)

# ---------- Session ----------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content":
            "👋 Hello! I'm **VoyageAI**.\n\n"
            "I can help you plan trips anywhere in the world.\n\n"
            "Where would you like to travel today?"
        }
    ]

# ---------- Sidebar ----------
with st.sidebar:
    st.title("✈️ VoyageAI")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content":
                "👋 Hello! I'm **VoyageAI**.\n\n"
                "Where would you like to travel today?"
            }
        ]

        llm = GoogleGenAI(
            model="gemini-3.6-flash"
        )

        st.session_state.bot = VoyageAI(llm)
        st.rerun()

    st.divider()

    st.markdown("### About")
    st.write("🤖 Powered by Gemini")
    st.write("✈️ AI Travel Planner")

# ---------- Title ----------
st.title("✈️ VoyageAI")

# ---------- Chat ----------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------- Input ----------
prompt = st.chat_input("Ask me about your next trip...")

if prompt:

    # Show user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # Call chatbot
    with st.spinner("Thinking..."):

        result = asyncio.run(
            st.session_state.bot.chat(prompt)
        )

    # Display reply
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result.reply
        }
    )

    with st.chat_message("assistant"):
        st.markdown(result.reply)

        if result.itinerary_generated:

            st.success("✅ Itinerary Generated!")

            if result.pdf_path:

                with open(result.pdf_path, "rb") as f:

                    st.download_button(
                        "📄 Download PDF",
                        data=f,
                        file_name="itinerary.pdf",
                        mime="application/pdf",
                    )

            elif result.markdown_path:

                with open(result.markdown_path, "rb") as f:

                    st.download_button(
                        "📝 Download Markdown",
                        data=f,
                        file_name="itinerary.md",
                        mime="text/markdown",
                    )