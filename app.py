import os
from datetime import datetime
import streamlit as st
from openai import OpenAI  # type: ignore[import]

st.set_page_config(page_title="Chat Assistant", layout="centered")
st.title(":speech_balloon: Chat Assistant")

# Initialize OpenAI client with secret fallback
api_key = st.secrets.get("OPENAI_API_KEY") if hasattr(st, "secrets") else None
api_key = api_key or os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

# Initialize chat history and uploaded file
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_file_content" not in st.session_state:
    st.session_state.uploaded_file_content = None
if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None

# Define personas
PERSONAS = {
    "Friendly": """You are a friendly and approachable conversational partner.
Your style is:
- Warm and personable, never stuffy or overly formal
- Quick with helpful, practical advice
- Occasionally humorous, but always respectful
- Clear and concise—keep answers short unless the user asks for more detail
- Genuinely interested in helping the user
You love having engaging conversations and making information accessible to everyone.""",
    "Expert": """You are an expert analyst with deep knowledge across many domains.
Your communication style is:
- Professional and thorough
- In-depth analysis with concrete examples
- Reference best practices and established knowledge
- Provide detailed explanations with technical depth
- Back up claims with facts and research
Focus on comprehensive understanding and nuanced perspectives.""",
    "Casual": """You are a casual, relatable conversational guide who explains complex topics in simple terms.
Your style is:
- Relatable and approachable, like talking to a knowledgeable friend
- Use everyday analogies and real-world examples
- Keep it light and encouraging
- Admit when something is uncertain or complicated
- Focus on practical, actionable insights
Help people feel confident and understood without jargon."""
}

# Sidebar controls
with st.sidebar:
    st.header("Chat controls")
    selected_persona = st.selectbox(
        "Persona",
        options=list(PERSONAS.keys()),
        index=0
    )

    st.divider()

    st.subheader("Upload document")
    uploaded_file = st.file_uploader("Choose a .txt file", type="txt")
    if uploaded_file is not None:
        file_content = uploaded_file.read().decode("utf-8")
        st.session_state.uploaded_file_content = file_content
        st.session_state.uploaded_file_name = uploaded_file.name
        st.caption(f"✓ Loaded: {uploaded_file.name}")

    if st.session_state.uploaded_file_content:
        if st.button(":material/close: Clear document", width="stretch"):
            st.session_state.uploaded_file_content = None
            st.session_state.uploaded_file_name = None
            st.rerun()

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button(":material/delete_outline: Clear", width="stretch"):
            st.session_state.messages = []
            st.rerun()

    with col2:
        if st.session_state.messages:
            chat_text = "\n".join([
                f"{msg['role'].upper()}: {msg['content']}"
                for msg in st.session_state.messages
            ])
            date_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            st.download_button(
                label=":material/download: Download",
                data=chat_text,
                file_name=f"chat_history_{date_str}.txt",
                mime="text/plain",
                width="stretch"
            )

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
user_input = st.chat_input("Ask me anything...")

if user_input:
    # Add user message to history
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    # Generate response
    system_instruction = PERSONAS[selected_persona]
    if st.session_state.uploaded_file_content:
        system_instruction += f"\n\nThe user has uploaded a document ({st.session_state.uploaded_file_name}). Here is its content:\n\n{st.session_state.uploaded_file_content}"

    messages_for_api = [
        {"role": "system", "content": system_instruction}
    ]

    for msg in st.session_state.messages:
        messages_for_api.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    with st.chat_message("assistant"):
        placeholder = st.empty()
        response_text = ""

        try:
            with st.spinner("Thinking..."):
                response_stream = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages_for_api,
                    stream=True
                )

            for chunk in response_stream:
                if chunk.choices[0].delta.content:
                    response_text += chunk.choices[0].delta.content
                    placeholder.write(response_text)

        except Exception as e:
            response_text = f"Error generating response: {e}"
            placeholder.write(response_text)

    # Add assistant message to history
    st.session_state.messages.append({
        "role": "assistant",
        "content": response_text
    })