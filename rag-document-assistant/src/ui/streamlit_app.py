"""Streamlit chat UI for the RAG assistant."""
import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="RAG Document Assistant", layout="wide")
st.title("📚 RAG Document Assistant")
st.caption("Ask questions about your documents. Every answer includes sources.")

# Status check
try:
    r = requests.get(f"{API_URL}/", timeout=5)
    status = r.json()
    st.sidebar.success(f"✅ Connected. {status['vector_count']} chunks indexed.")
except Exception as e:
    st.sidebar.error(f"❌ API not reachable: {e}")

# Conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "sources" in msg:
            with st.expander(f"📎 {len(msg['sources'])} sources"):
                for s in msg["sources"]:
                    st.markdown(f"**{s['file']}** (page {s['page']})")
                    st.caption(s["excerpt"])

# Input
if user_input := st.chat_input("Ask a question..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)
    
    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            try:
                r = requests.post(
                    f"{API_URL}/query",
                    json={"question": user_input, "k": 4},
                    timeout=60,
                )
                r.raise_for_status()
                result = r.json()
                
                st.write(result["answer"])
                
                with st.expander(f"📎 {len(result['sources'])} sources"):
                    for s in result["sources"]:
                        st.markdown(f"**{s['file']}** (page {s['page']})")
                        st.caption(s["excerpt"])
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                })
            except Exception as e:
                st.error(f"Query failed: {e}")
