# Chat Assistant - Code Explanation & Help Guide

A Streamlit-based chat application that lets you have conversations with Claude (via OpenAI's GPT-4o-mini) with three different persona styles and the ability to upload documents for context.

---

## Quick Start

### For Users:
1. Visit the app at: https://payment-assistant-yx6c2ydmffuijxzdxnjbza.streamlit.app/
2. Select a persona (Friendly, Expert, or Casual) from the sidebar
3. Optionally upload a .txt file to ask questions about it
4. Type in the chat box and press Enter
5. Download your chat history with the Download button

### For Developers:
1. Clone the repo: `git clone https://github.com/vinita650/payment-assistant.git`
2. Install dependencies: `pip install -r requirements.txt`
3. Set your API key: `export OPENAI_API_KEY="sk-proj-..."`
4. Run locally: `streamlit run app.py`

---

## Architecture Overview

### Core Components

```
app.py (155 lines)
├── Setup & Imports (lines 1-11)
├── Session State Initialization (lines 13-19)
├── Personas Definition (lines 21-47)
├── Sidebar UI (lines 49-94)
│   ├── Persona Selector
│   ├── File Uploader
│   ├── Clear Document Button
│   ├── Clear Chat Button
│   └── Download Chat Button
├── Chat Display (lines 96-99)
├── Chat Input (lines 101-102)
└── Message Processing (lines 104-155)
    ├── Store Message
    ├── Build System Prompt
    ├── Call OpenAI API
    ├── Stream Response
    └── Save to History
```

---

## Line-by-Line Breakdown

### Lines 1-3: Imports
```python
import os
import streamlit as st
from openai import OpenAI
```
- `os`: Access environment variables
- `streamlit`: Web framework for building the UI
- `OpenAI`: Official Python client for the OpenAI API

### Lines 5-6: Page Configuration
```python
st.set_page_config(page_title="Chat Assistant", layout="centered")
st.title(":speech_balloon: Chat Assistant")
```
- Configures browser tab title and centers content
- Displays the main heading with emoji

### Lines 8-11: API Client Setup
```python
api_key = st.secrets.get("OPENAI_API_KEY") if hasattr(st, "secrets") else None
api_key = api_key or os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)
```
**Security Priority:** Tries Streamlit Secrets first (preferred on Streamlit Cloud), then falls back to environment variables (local development).

### Lines 13-19: Session State Initialization
```python
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_file_content" not in st.session_state:
    st.session_state.uploaded_file_content = None
if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None
```
**Why this matters:** Streamlit reruns the entire script on every interaction. Session state persists data across reruns, so:
- `messages`: Keeps chat history visible
- `uploaded_file_content`: Keeps the file in memory between messages
- `uploaded_file_name`: Displays which file was uploaded

### Lines 21-47: Persona Definitions
```python
PERSONAS = {
    "Friendly": "...",
    "Expert": "...",
    "Casual": "..."
}
```
System prompts that define the AI's behavior. Each is sent to the API to shape how the model responds.

### Lines 49-72: Sidebar - Persona & File Upload
```python
with st.sidebar:
    st.header("Chat controls")
    selected_persona = st.selectbox("Persona", ...)
    st.divider()
    st.subheader("Upload document")
    uploaded_file = st.file_uploader("Choose a .txt file", type="txt")
    if uploaded_file is not None:
        file_content = uploaded_file.read().decode("utf-8")
        st.session_state.uploaded_file_content = file_content
        st.session_state.uploaded_file_name = uploaded_file.name
    if st.session_state.uploaded_file_content:
        if st.button(":material/close: Clear document", ...):
            st.session_state.uploaded_file_content = None
            st.rerun()
```
**User interactions:**
- Dropdown to pick persona
- File uploader (accepts only `.txt`)
- Button to clear the uploaded file

### Lines 76-94: Sidebar - Chat Controls
```python
col1, col2 = st.columns(2)
with col1:
    if st.button(":material/delete_outline: Clear", ...):
        st.session_state.messages = []
        st.rerun()
with col2:
    if st.session_state.messages:
        chat_text = "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in st.session_state.messages])
        st.download_button(
            label=":material/download: Download",
            data=chat_text,
            file_name="chat_history.txt",
            mime="text/plain",
        )
```
**Two-button layout:**
- **Clear:** Deletes all messages and reruns the app
- **Download:** Formats messages and triggers a download (only shows if messages exist)

### Lines 96-99: Display Chat History
```python
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
```
Renders all stored messages. Streamlit automatically styles them differently for "user" vs "assistant" roles.

### Lines 101-102: Chat Input
```python
user_input = st.chat_input("Ask me anything...")
```
Creates a text input box at the bottom. Only the code inside the `if user_input:` block runs when text is submitted.

### Lines 104-155: Process Message & Generate Response

#### Store User Message (lines 106-109)
```python
st.session_state.messages.append({
    "role": "user",
    "content": user_input
})
```
Saves the user's input to history immediately.

#### Display User Message (lines 112-113)
```python
with st.chat_message("user"):
    st.write(user_input)
```
Shows it on screen right away (doesn't wait for AI response).

#### Build System Prompt (lines 116-118)
```python
system_instruction = PERSONAS[selected_persona]
if st.session_state.uploaded_file_content:
    system_instruction += f"\n\nThe user has uploaded a document ({st.session_state.uploaded_file_name}). Here is its content:\n\n{st.session_state.uploaded_file_content}"
```
**Key logic:** If a file is uploaded, it's appended to the system prompt, so the AI reads it before answering.

#### Build API Message List (lines 120-128)
```python
messages_for_api = [{"role": "system", "content": system_instruction}]
for msg in st.session_state.messages:
    messages_for_api.append({"role": msg["role"], "content": msg["content"]})
```
Creates the payload for the OpenAI API:
1. System message (tells AI how to behave + document if present)
2. All chat history (gives AI context)

#### Stream Response (lines 130-145)
```python
with st.chat_message("assistant"):
    placeholder = st.empty()
    response_text = ""
    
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
```
**Streaming logic:**
- `placeholder = st.empty()`: Reserve space for the response
- `stream=True`: Get response token-by-token (feels faster)
- Loop through chunks and accumulate text
- `placeholder.write()`: Update the same spot as new tokens arrive

#### Error Handling (lines 147-149)
```python
except Exception as e:
    response_text = f"Error generating response: {e}"
    placeholder.write(response_text)
```
If the API fails, display the error instead of crashing.

#### Save to History (lines 152-155)
```python
st.session_state.messages.append({
    "role": "assistant",
    "content": response_text
})
```
Stores the AI's response so it persists and appears in the next app render.

---

## Features Explained

### 1. Personas
Three conversation styles you can switch between:
- **Friendly**: Warm, approachable, conversational
- **Expert**: Professional, data-driven, detailed
- **Casual**: Relatable, uses analogies, light-hearted

Each persona is a system prompt sent to the API on every request.

### 2. Document Upload
- Upload any .txt file
- File content is appended to the system prompt
- AI can answer questions about the document
- Click "Clear document" to remove it

### 3. Chat History
- All messages stored in `session_state.messages`
- Persists across page refreshes
- Can be downloaded as `.txt` file

### 4. Streaming Response
- API returns response token-by-token
- UI updates in real-time as text arrives
- Shows "Thinking..." spinner while waiting

---

## Data Flow Diagram

```
User Types Message
        ↓
    [User Input Box]
        ↓
Add to st.session_state.messages
Display immediately
        ↓
Get selected persona system prompt
If file uploaded → append to system prompt
        ↓
Build messages_for_api = [system_message, ...all_history]
        ↓
Call OpenAI API with gpt-4o-mini (stream=True)
        ↓
Loop through response chunks
Accumulate text
Update UI in real-time
        ↓
Save AI response to st.session_state.messages
        ↓
Next render displays full conversation
```

---

## Known Limitations & Scaling Issues

### ⚠️ Large Document Problem
If you upload a 500+ page document:
1. **Token limit exceeded** — gpt-4o-mini has a 128K token limit; large docs can exceed this
2. **Cost explosion** — Every message sends the entire document to the API
3. **Latency** — Processing huge context takes time
4. **Memory** — Storing large files in session state uses RAM

**Solution:** Implement RAG (Retrieval Augmented Generation) with embeddings to search for relevant sections instead of sending the whole document.

### Other Limitations
- File uploader only accepts `.txt` (no PDF, Word, etc.)
- No authentication (anyone can use it)
- No rate limiting (could be abused)
- Messages stored in memory only (lost on server restart)

---

## Environment Setup

### Local Development
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY="sk-proj-your-key-here"

# Run app
streamlit run app.py
```

### Streamlit Cloud Deployment
1. Push code to GitHub
2. Go to https://share.streamlit.io/
3. Sign in with GitHub
4. Click "Create app"
5. Select your repo and main file (`app.py`)
6. Add API key in **Settings → Secrets**:
   ```
   OPENAI_API_KEY = "sk-proj-your-key-here"
   ```

---

## File Structure

```
payment-assistant/
├── app.py                 # Main application (this file)
├── requirements.txt       # Python dependencies
├── APP_HELP.md           # This documentation
├── README.md             # Project overview
└── .streamlit/
    └── config.toml       # Streamlit configuration (optional)
```

---

## Troubleshooting

### "Missing credentials" Error
- Check that API key is set in Streamlit Secrets (Cloud) or `OPENAI_API_KEY` env var (local)
- Restart the app after adding the secret

### Chat not appearing
- Clear browser cache and refresh
- Check that `session_state` is initialized (lines 13-19)

### File upload fails
- Only `.txt` files are accepted
- File must be under 100MB (Streamlit limit)
- Encoding must be UTF-8

### Slow responses
- Large documents slow down API
- Check OpenAI API status at https://status.openai.com
- Upgrade to a faster model if needed

---

## Code Quality Notes

### Security ✓
- API key never committed to code
- Uses Streamlit Secrets (best practice)
- Environment variable fallback for local dev

### Performance ✓
- Streaming response for perceived speed
- Session state prevents reloading data
- File stored once, reused across messages

### UX ✓
- Real-time message display
- Error handling for API failures
- Clear visual feedback (spinner, loaded indicator)

### Could Improve ✗
- No input validation (XSS risk if HTML in file)
- No rate limiting
- No user authentication
- No persistent storage (messages lost on server crash)

---

## API Reference

### OpenAI Client Calls
```python
response_stream = client.chat.completions.create(
    model="gpt-4o-mini",          # Fast, cheap model
    messages=messages_for_api,     # List of {role, content} dicts
    stream=True                    # Get response token-by-token
)
```

### Streamlit Widgets Used
- `st.set_page_config()` — Page title & layout
- `st.sidebar` — Side panel
- `st.selectbox()` — Dropdown menu
- `st.file_uploader()` — File upload
- `st.button()` — Click button
- `st.chat_message()` — Chat bubble
- `st.chat_input()` — Message input box
- `st.download_button()` — Download file
- `st.spinner()` — Loading indicator
- `st.write()` — Display text

---

## Future Enhancement Ideas

1. **Multi-file upload** — Support multiple documents
2. **Chat export formats** — JSON, PDF, Markdown
3. **Conversation history** — Database to save old chats
4. **RAG integration** — Use embeddings for large documents
5. **Custom personas** — Let users define their own
6. **Token counting** — Show estimated cost before API call
7. **User authentication** — Login system
8. **Rate limiting** — Prevent abuse

---

## Questions?

Refer to:
- Streamlit docs: https://docs.streamlit.io/
- OpenAI docs: https://platform.openai.com/docs/
- This file's line-by-line explanation section
