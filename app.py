# app.py
import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from main import chat_once

st.set_page_config(page_title="Cal.com Chatbot", page_icon="🗓️")
st.title("🗓️ Cal.com Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = [
        SystemMessage("👋 Hi! I can help you with Cal.com: book a meeting, show your scheduled events, cancel or reschedule them. What would you like to do?")
    ]

# render chat history
for m in st.session_state.messages:
    if isinstance(m, HumanMessage):
        role = "user"
    elif isinstance(m, AIMessage):
        role = "assistant"
    elif isinstance(m, SystemMessage):
        role = "assistant"  # render system messages as assistant bubble
    else:
        role = "assistant"

    with st.chat_message(role):
        st.markdown(m.content)

if prompt := st.chat_input("Say something..."):
    # show user bubble
    st.session_state.messages.append(HumanMessage(prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    # run backend logic
    result = chat_once(prompt)

    # show bot bubble
    st.session_state.messages.append(AIMessage(result["text"]))
    with st.chat_message("assistant"):
        st.markdown(result["text"])
