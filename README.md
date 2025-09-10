# 🗓️ Cal.com Chatbot (LangChain + OpenAI + Streamlit)

An interactive chatbot that integrates with **Cal.com** so users can **book**, **list**, **cancel**, and **reschedule** meetings via natural language.  
Built with **Python**, **LangChain** function calling, and a **Streamlit** web UI.

---

## ✨ Features

- **Book a meeting** (slot-filling): collects attendee name, email, timezone, start time, reason, duration → books if available.
- **List scheduled events**: lookup by the attendee’s email (only shows *their* bookings with you).
- **Cancel a meeting**: by `(email + start_time)`.
- **Reschedule a meeting**: to a new time using `(email + old_start_time)` and requires `new_start_time`.
- **Interactive Web UI** (Streamlit) + **CLI** fallback.
- Robust **tool-call flow**: handles missing fields (asks short follow-ups) and threads **ToolMessage** replies correctly.

---

## 🧱 Architecture

├── app.py # Streamlit web UI (chat bubbles, session state)
├── main.py # chat_once() loop, tool-call orchestration (ToolMessage, validation)
├── tools.py # LangChain tools: add/list/cancel/reschedule + HTTP calls to Cal.com
├── input_structure.py # Pydantic models for tool schemas
├── config.py # (optional) central config/env loader
├── requirements.txt
├── .env.example # sample environment variables
└── README.md

### How it works (high level)
1. User types in the chat (UI) → `chat_once()` appends a `HumanMessage`.
2. Model decides to **ask a question** (no tool call) or **emit a tool_call** (function call).
3. If tool_call:
   - We **validate inputs** (slot-filling). If missing, we:
     - reply with a **ToolMessage** to satisfy the API threading rule, and
     - ask one **short, targeted** follow-up.
   - If complete, we **run the tool**, then send a **ToolMessage** with the tool result.
4. We invoke the model again to **summarize** the outcome in plain language.

---

## 🔑 Prerequisites

- Python **3.9+**
- Cal.com account + API key
- OpenAI API key

---

## ⚙️ Setup

1) **Clone & create venv**
```bash
git clone <your-repo-url>
cd calcom-chatbot
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows