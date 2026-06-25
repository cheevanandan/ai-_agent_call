# 📞 VYRA AI Voice Receptionist Application

A premium web-application portal demonstrating the **Actual AI Agent Architecture** for handling automated customer calls. It includes a FastAPI backend, a Streamlit dashboard, a real-time speech interaction module, and a live memory state tracker.

---

## 🏗️ Architecture Design

```
Customer Calls
      │
      ▼
Human Agent Availability Checker
      │
      ├── Available ────► Transferred to Human Agent
      │
      ▼ (No Agent Available)
AI Agent Activates
      │
      ▼
Google Speech-to-Text V2 / Web Speech API (STT)
      │
      ▼
Gemini 2.5 Flash (with Multilingual support: English, Tamil, Tanglish)
      │
      ▼
Live Volatile Memory Buffer (call_context dictionary)
      │
      ▼
Customer Detail Collection (Name, Purpose, Urgency, Callback Time, Phone)
      │
      ▼
Summary Generation & Dashboard Push
      │
      ▼
Memory Flushed immediately (`call_context.clear()`)
      │
      ▼
Call Ends
```

---

## 🛠️ Project Stack

- **Telephony**: Twilio / Exotel Integration (endpoints pre-configured).
- **Speech Input (STT)**: Browser Web Speech API (`webkitSpeechRecognition`) for instant local testing, or Google Speech-to-Text V2 for production.
- **LLM**: Gemini 2.5 Flash (via Google Generative AI SDK) for conversation and extraction.
- **Speech Output (TTS)**: Browser Web Speech API (`speechSynthesis`) for local voice output, or Google Cloud Text-to-Speech / Gemini Live Audio for production.
- **Memory**: Volatile Python In-Memory Dictionary (`call_context`).
- **Backend Framework**: FastAPI.
- **Frontend Dashboard**: Streamlit.

---

## ⚙️ Setup Instructions

### 1. Configure the Environment
Ensure Python 3.10+ is installed, then copy `.env.example` to create your own `.env` file:
```bash
cp .env.example .env
```
Open `.env` and fill in your Gemini API Key:
```env
GEMINI_API_KEY=AIzaSy...
```
*Note: If `GEMINI_API_KEY` is not provided, the application will automatically fall back to **Demo Mock Mode** so you can test the conversation flow, Tamil detection, and data dashboard immediately.*

### 2. Install Dependencies
Run the following to install requirements:
```bash
pip install -r requirements.txt
```

### 3. Run the Backend (FastAPI)
Launch the FastAPI server using `uvicorn`:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Run the Frontend Dashboard (Streamlit)
In a separate terminal, launch the Streamlit interface:
```bash
streamlit run streamlit_app.py
```

---

## 🧪 Testing the Simulation

1. Open your browser to the Streamlit app (usually `http://localhost:8501`).
2. Verify the **Backend Status** in the sidebar shows **Connected**.
3. Toggle the **Human Representatives Available** switch:
   - **On (Available)**: Click "📞" (Call) -> Routes call directly to a simulated Human Agent.
   - **Off (Busy)**: Click "📞" (Call) -> Routes to the AI Call Receptionist.
4. When talking to the AI Receptionist:
   - Use your microphone to reply, or type text in the field below.
   - Speak in **English**, **Tamil (தமிழ்)**, or **Tanglish (e.g. "unga name enna?", "room booking pananum")** — the agent will dynamically detect the language and switch.
   - **Interruption Handling**: Start talking while the agent is reading a response. The agent will immediately cancel its voice output and listen to you.
   - Watch the **In-Memory Python Dictionary (call_context)** update live.
   - Watch the **Active Agent Architecture** flow steps highlight green in real-time.
   - Approve the details when asked "Is everything correct?".
   - Once confirmed, the agent finishes the call, triggers `call_context.clear()` (clearing the dictionary to `{}` instantly), and pushes the summary log to the **Human Agent Dashboard**.

---

## 📞 Production Twilio Integration

The FastAPI backend exposes fully functional, Twilio-compatible webhooks:
- **Voice Request URL**: `http://<your-public-domain>/twilio/voice`
- **Voice Method**: `POST`

### How it works:
1. When a customer calls your Twilio number, Twilio sends a POST request to `/twilio/voice`.
2. The endpoint checks availability. If busy, it speaks the greeting and starts a `<Gather>` loop.
3. Every speech result from the customer is sent to `/twilio/gather`, which updates the volatile `call_context`, queries Gemini 2.5 Flash, and returns the next spoken TwiML response.
4. When the call is confirmed, the server records the callback request, flushes memory, and hangs up.
