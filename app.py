import streamlit as st
import requests

# Setup
API_URL = "http://localhost:8000"

st.set_page_config(page_title="Gen AI Doc Assistant", layout="wide")
st.title("🧪 ChemRAG: AI Research Assistant")

# --- SIDEBAR: UPLOAD SECTION ---
with st.sidebar:
    st.header("📂 Document Upload")
    uploaded_file = st.file_uploader("Upload a PDF", type="pdf")
    
    if uploaded_file is not None:
        if st.button("Process Document"):
            with st.spinner("Ingesting document..."):
                try:
                    # Send file to FastAPI Backend
                    files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                    response = requests.post(f"{API_URL}/upload", files=files)
                    
                    if response.status_code == 200:
                        st.success(f"✅ Indexed {response.json()['chunks_added']} chunks!")
                    else:
                        st.error("❌ Upload failed.")
                except Exception as e:
                    st.error(f"Error: {e}")

st.header("💬 Chat with your Data")

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask a question about the uploaded PDF..."):
    # 1. Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Get Bot Response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(f"{API_URL}/chat", json={"query": prompt})
                if response.status_code == 200:
                    answer = response.json()["answer"]
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error("Backend Error.")
            except:
                st.error("Connection Error. Is the backend running?")