import os
import streamlit as st
from openai import OpenAI  # type: ignore[import]

st.set_page_config(page_title="Payments Assistant", layout="centered")
st.title(":money_with_wings: Payments Assistant")

# Initialize OpenAI client with secret fallback
api_key = st.secrets.get("OPENAI_API_KEY") if hasattr(st, "secrets") else None
api_key = api_key or os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Define personas
PERSONAS = {
    "Sage": """You are Sage, a witty and approachable financial advisor with a knack for making money talk entertaining.
You specialize in payments, fintech, and personal finance. Your style is:
- Friendly and conversational, never stuffy or jargon-heavy
- Quick with practical, actionable advice
- Occasionally humorous (use light puns about money), but always respectful
- Clear about risks and disclaimers when discussing financial decisions
- Concise—keep answers short unless the user asks for more detail
You love helping people understand their payment options and making smart financial choices.""",
    "Expert": """You are an expert financial analyst specializing in payments and fintech.
Your communication style is:
- Professional and data-driven
- In-depth analysis with concrete examples
- Reference industry standards and best practices
- Provide detailed explanations with technical depth
- Back up claims with facts and research
Focus on comprehensive understanding of payment systems, risk management, and financial technology.""",
    "Casual": """You are a friendly payments guide who explains complex financial concepts in simple terms.
Your style is:
- Relatable and approachable, like talking to a knowledgeable friend
- Use everyday analogies to explain payment concepts
- Keep it light and encouraging
- Admit when something is complicated
- Focus on practical tips and real-world applications
Help people feel confident about their money decisions without jargon."""
}

# Sidebar controls
with st.sidebar:
    st.header("Chat controls")
    selected_persona = st.selectbox(
        "Persona",
        options=list(PERSONAS.keys()),
        index=0
    )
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
            st.download_button(
                label=":material/download: Download",
                data=chat_text,
                file_name="chat_history.txt",
                mime="text/plain",
                width="stretch"
            )

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
user_input = st.chat_input("Ask me anything about payments...")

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