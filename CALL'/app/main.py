import os
import logging
from fastapi import FastAPI, Request, Form
from fastapi.responses import Response, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List

from app.agent import ReceptionistAgent

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Call Receptionist API")

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Runtime Memory
# "Call mudinja udane memory clear: call_context.clear()"
call_context: Dict[str, str] = {
    "name": "",
    "phone": "",
    "purpose": "",
    "priority": "",
    "callback_time": ""
}

# Conversation history tracking for Gemini API context
conversation_history: List[Dict[str, Any]] = []

# Call Summaries sent to the "Human Agent Dashboard"
call_summaries: List[Dict[str, Any]] = []

# Application state
system_state = {
    "human_available": False,
    "active_call_id": None,
    "caller_phone": "+14155552671",  # Simulated caller phone
    "current_step": "idle",          # Tracks active step in AI Agent Architecture
}

agent = ReceptionistAgent()

class RespondRequest(BaseModel):
    user_input: str
    call_context: Dict[str, str] = None
    conversation_history: List[Dict[str, Any]] = None

class ToggleHumanRequest(BaseModel):
    available: bool

@app.get("/")
def read_root():
    return {"message": "AI Call Receptionist Server is running."}

# ==========================================
# SIMULATOR API ENDPOINTS (For Streamlit UI)
# ==========================================

@app.post("/api/call/start")
def start_call():
    global call_context, conversation_history
    
    # 1. Human Agent Availability Checker
    if system_state["human_available"]:
        system_state["current_step"] = "human_agent"
        return {
            "status": "transferred",
            "response_text": "Connecting you to an available human agent...",
            "context": {},
            "conversation_history": [],
            "step": "human_agent"
        }
    
    # 2. No Agent Available -> AI Agent Activates
    system_state["current_step"] = "ai_activated"
    
    # Clear any previous session details
    call_context.clear()
    call_context.update({
        "name": "",
        "phone": "",
        "purpose": "",
        "priority": "",
        "callback_time": ""
    })
    conversation_history.clear()
    
    # Initial Greeting
    greeting = (
        "Hello. Thank you for calling. All our representatives are currently assisting other customers. "
        "I can collect your details and arrange a callback. May I know your name please?"
    )
    
    # Track the initial greeting in LLM conversation history
    conversation_history.append({"role": "user", "parts": ["[Incoming Call]"]})
    conversation_history.append({"role": "model", "parts": [greeting]})
    
    # Move step to details collection
    system_state["current_step"] = "collecting_details"
    
    return {
        "status": "active",
        "response_text": greeting,
        "context": call_context.copy(),
        "conversation_history": conversation_history.copy(),
        "step": system_state["current_step"]
    }

@app.post("/api/call/respond")
def respond_call(req: RespondRequest):
    global call_context, conversation_history, call_summaries
    
    user_input = req.user_input
    
    # Check if we are running in stateless mode (client passed context and history)
    is_stateless = req.call_context is not None and req.conversation_history is not None
    
    active_context = req.call_context if is_stateless else call_context
    active_history = req.conversation_history if is_stateless else conversation_history
    
    # Track user response in history
    active_history.append({"role": "user", "parts": [user_input]})
    system_state["current_step"] = "processing_input"
    
    # Process turn with Gemini agent (or fallback mock)
    # Give it the current context and conversation history
    result = agent.process_turn(
        conversation_history=active_history,
        user_input=user_input,
        current_context=active_context,
        caller_phone=system_state["caller_phone"]
    )
    
    # Update local runtime memory in-place
    extracted_context = result.get("context", {})
    for key in ["name", "phone", "purpose", "priority", "callback_time"]:
        if key in extracted_context:
            active_context[key] = extracted_context[key]
            
    # Track agent response in history
    response_text = result.get("response_text", "")
    active_history.append({"role": "model", "parts": [response_text]})
    
    is_confirmed = result.get("is_confirmed", False)
    call_ended = result.get("call_ended", False)
    
    # Active architecture step updates
    if is_confirmed:
        system_state["current_step"] = "summary_generation"
    else:
        system_state["current_step"] = "collecting_details"
        
    if call_ended:
        # Final Action: Generate summary and send to dashboard
        system_state["current_step"] = "send_summary"
        
        # Generate summary
        summary_text = (
            f"Caller {active_context.get('name')} requested a callback regarding "
            f"'{active_context.get('purpose')}' with priority {active_context.get('priority')}. "
            f"Preferred callback time: {active_context.get('callback_time')}. "
            f"Contact number confirmed as: {active_context.get('phone')}."
        )
        
        summary_payload = {
            "name": active_context.get("name"),
            "phone": active_context.get("phone") or system_state["caller_phone"],
            "purpose": active_context.get("purpose"),
            "priority": active_context.get("priority") or "MEDIUM",
            "callback_time": active_context.get("callback_time"),
            "summary": summary_text
        }
        
        # Add to dashboard in-memory store
        call_summaries.append(summary_payload)
        
        # Call mudinja udane memory clear (if not stateless, otherwise clean state returned anyway)
        if not is_stateless:
            call_context.clear()
            conversation_history.clear()
            
        system_state["current_step"] = "end_call"
        
        return {
            "status": "ended",
            "response_text": response_text,
            "context": {},
            "conversation_history": [],
            "step": "idle",
            "summary": summary_payload,
            "detected_language": result.get("detected_language", "english")
        }
        
    return {
        "status": "active",
        "response_text": response_text,
        "context": active_context,
        "conversation_history": active_history,
        "step": system_state["current_step"],
        "detected_language": result.get("detected_language", "english")
    }

@app.post("/api/call/end")
def end_call():
    global call_context, conversation_history
    
    # Force call end and instant clear
    call_context.clear()
    conversation_history.clear()
    system_state["current_step"] = "idle"
    
    return {
        "status": "ended",
        "response_text": "Call ended and context cleared.",
        "context": {}
    }

@app.get("/api/call/state")
def get_call_state():
    return {
        "call_context": call_context,
        "current_step": system_state["current_step"],
        "human_available": system_state["human_available"],
        "conversation_length": len(conversation_history)
    }

@app.get("/api/call/summaries")
def get_summaries():
    return call_summaries

@app.post("/api/call/toggle-human")
def toggle_human(req: ToggleHumanRequest):
    system_state["human_available"] = req.available
    return {"human_available": system_state["human_available"]}


# ==========================================
# TWILIO PRODUCTION WEBHOOK ENDPOINTS
# ==========================================

@app.post("/twilio/voice")
async def twilio_voice():
    """
    Twilio voice entry webhook.
    Toggles routing based on human representative availability.
    """
    global call_context, conversation_history
    
    # 1. Human Availability Checker
    if system_state["human_available"]:
        # Route directly to Human Agent
        twiml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Response>'
            '  <Say voice="Polly.Amy">Connecting you to an available representative. Please hold.</Say>'
            '  <Dial>+15555555555</Dial>'
            '</Response>'
        )
        return Response(content=twiml, media_type="application/xml")
    
    # 2. No Agent Available -> AI Agent Activates
    call_context.clear()
    call_context.update({
        "name": "",
        "phone": "",
        "purpose": "",
        "priority": "",
        "callback_time": ""
    })
    conversation_history.clear()
    
    greeting = (
        "Hello. Thank you for calling. All our representatives are currently assisting other customers. "
        "I can collect your details and arrange a callback. May I know your name please?"
    )
    conversation_history.append({"role": "user", "parts": ["[Incoming Call]"]})
    conversation_history.append({"role": "model", "parts": [greeting]})
    
    # TwiML response with Gather element for Speech recognition (STT V2)
    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        f'  <Say voice="Polly.Amy">{greeting}</Say>'
        '  <Gather input="speech" action="/twilio/gather" timeout="4" speechTimeout="auto" language="en-IN">'
        '    <Say voice="Polly.Amy">Please speak your name after the beep.</Say>'
        '  </Gather>'
        '  <Say voice="Polly.Amy">We did not receive any input. Goodbye.</Say>'
        '  <Hangup/>'
        '</Response>'
    )
    return Response(content=twiml, media_type="application/xml")

@app.post("/twilio/gather")
async def twilio_gather(request: Request):
    """
    Twilio gather callback. Processes user speech and continues conversational collection.
    """
    global call_context, conversation_history, call_summaries
    
    form_data = await request.form()
    user_input = form_data.get("SpeechResult", "")
    caller_sid = form_data.get("From", system_state["caller_phone"])
    
    if not user_input:
        # Reprompt user if nothing heard
        twiml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Response>'
            '  <Say voice="Polly.Amy">I did not catch that. Could you please say that again?</Say>'
            '  <Gather input="speech" action="/twilio/gather" timeout="4" speechTimeout="auto" language="en-IN"/>'
            '</Response>'
        )
        return Response(content=twiml, media_type="application/xml")

    # Add to speech history
    conversation_history.append({"role": "user", "parts": [user_input]})
    
    # Process turn with AI Agent
    result = agent.process_turn(
        conversation_history=conversation_history,
        user_input=user_input,
        current_context=call_context,
        caller_phone=caller_sid
    )
    
    # Sync context
    extracted_context = result.get("context", {})
    for key in call_context:
        if key in extracted_context:
            call_context[key] = extracted_context[key]
            
    response_text = result.get("response_text", "")
    conversation_history.append({"role": "model", "parts": [response_text]})
    
    is_confirmed = result.get("is_confirmed", False)
    call_ended = result.get("call_ended", False)
    
    if call_ended:
        # Save summary
        summary_text = (
            f"Caller {call_context.get('name')} requested a callback regarding "
            f"'{call_context.get('purpose')}' with priority {call_context.get('priority')}. "
            f"Preferred callback time: {call_context.get('callback_time')}. "
            f"Contact number confirmed as: {call_context.get('phone')}."
        )
        call_summaries.append({
            "name": call_context.get("name"),
            "phone": call_context.get("phone") or caller_sid,
            "purpose": call_context.get("purpose"),
            "priority": call_context.get("priority") or "MEDIUM",
            "callback_time": call_context.get("callback_time"),
            "summary": summary_text
        })
        
        # Clear context immediately on call finish
        # "call_context.clear()"
        call_context.clear()
        conversation_history.clear()
        
        twiml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Response>'
            f'  <Say voice="Polly.Amy">{response_text}</Say>'
            '  <Hangup/>'
            '</Response>'
        )
        return Response(content=twiml, media_type="application/xml")
    
    # Continue conversation
    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        f'  <Say voice="Polly.Amy">{response_text}</Say>'
        '  <Gather input="speech" action="/twilio/gather" timeout="4" speechTimeout="auto" language="en-IN"/>'
        '</Response>'
    )
    return Response(content=twiml, media_type="application/xml")
