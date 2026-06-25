# pyrefly: ignore [missing-import]
import streamlit as st
# pyrefly: ignore [missing-import]
import streamlit.components.v1 as components
import requests
import json
import time

# Set page configurations
st.set_page_config(
    page_title="AI Call Receptionist Portal",
    page_icon="📞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Design & Aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Sleek card containers */
    .dashboard-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(8px);
    }
    
    .card-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    /* Glow highlights for pipeline steps */
    .step-box {
        padding: 10px 15px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        color: #888888;
        font-weight: 500;
        text-align: center;
        transition: all 0.3s ease;
        margin-bottom: 8px;
    }
    
    .step-active {
        background: rgba(16, 185, 129, 0.15) !important;
        border: 1px solid #10b981 !important;
        color: #10b981 !important;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.3);
        transform: scale(1.02);
    }
    
    .step-inactive-human {
        background: rgba(59, 130, 246, 0.1) !important;
        border: 1px solid #3b82f6 !important;
        color: #3b82f6 !important;
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.2);
    }
    
    /* Live memory table context styling */
    .memory-key {
        font-weight: 600;
        color: #a0aec0;
    }
    
    .memory-val-filled {
        color: #10b981;
        font-weight: bold;
        font-family: monospace;
    }
    
    .memory-val-empty {
        color: rgba(255, 255, 255, 0.2);
        font-style: italic;
    }
    
    /* Priority Tags */
    .priority-high {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid #ef4444;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .priority-medium {
        background: rgba(249, 115, 22, 0.2);
        color: #f97316;
        border: 1px solid #f97316;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .priority-low {
        background: rgba(59, 130, 246, 0.2);
        color: #3b82f6;
        border: 1px solid #3b82f6;
        padding: 2px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    
    /* Global Title styling */
    h1 {
        background: linear-gradient(135deg, #ffffff 0%, #a0aec0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# Port configuration
st.sidebar.title("⚙️ Server Configuration")
api_port = st.sidebar.number_input("FastAPI Backend Port", min_value=1, max_value=65535, value=8000)
BASE_URL = f"http://127.0.0.1:{api_port}"

# Quick health check of backend
backend_healthy = False
try:
    resp = requests.get(f"{BASE_URL}/", timeout=1)
    if resp.status_code == 200:
        backend_healthy = True
except Exception:
    pass

st.sidebar.markdown("### Backend Status")
if backend_healthy:
    st.sidebar.success(f"Connected to Backend on Port {api_port}")
else:
    st.sidebar.error(f"Cannot connect to Backend on port {api_port}.\nPlease run: `uvicorn app.main:app --reload`")
    st.sidebar.info("The application will not function properly without the FastAPI backend running.")

# Toggle Human Agent Availability
st.sidebar.markdown("### Human Agent availability")
human_available = st.sidebar.toggle("Human Representatives Available", value=False)
try:
    if backend_healthy:
        requests.post(f"{BASE_URL}/api/call/toggle-human", json={"available": human_available})
except Exception as e:
    pass

# Header Section
st.markdown("<h1>📞 VYRA AI Voice Receptionist Portal</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #a0aec0; margin-top: -15px;'>Real-time AI voice-agent call routing and live-dashboard simulation</p>", unsafe_allow_html=True)
st.markdown("<hr style='margin-bottom: 25px; border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)

# Main columns layout
col_left, col_right = st.columns([5, 6])

with col_left:
    st.markdown('<div class="card-title">📱 Live Call Simulator</div>', unsafe_allow_html=True)
    
    # HTML/JS Interactive Phone Component
    # Handled via Web Speech API in browser (STT and TTS)
    # Speaks to our FastAPI backend endpoints.
    # Includes interruption handling.
    phone_html_code = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');
            body {
                margin: 0;
                padding: 0;
                background: transparent;
                color: #ffffff;
                font-family: 'Outfit', sans-serif;
            }
            .phone-container {
                background: linear-gradient(145deg, #1b1e26, #12141a);
                border: 2px solid rgba(255,255,255,0.08);
                border-radius: 28px;
                padding: 25px;
                max-width: 440px;
                margin: 0 auto;
                box-shadow: 0 20px 50px rgba(0,0,0,0.5);
                text-align: center;
                position: relative;
                overflow: hidden;
            }
            .phone-header {
                font-size: 0.8rem;
                letter-spacing: 2px;
                color: #6c7d93;
                text-transform: uppercase;
                margin-bottom: 15px;
                font-weight: 600;
            }
            .phone-screen {
                background: #090a0d;
                border-radius: 18px;
                height: 240px;
                border: 1px solid rgba(255,255,255,0.05);
                margin-bottom: 20px;
                padding: 15px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                justify-content: flex-end;
                text-align: left;
            }
            .chat-bubble {
                padding: 10px 14px;
                border-radius: 12px;
                margin-bottom: 8px;
                font-size: 0.9rem;
                max-width: 80%;
                line-height: 1.4;
            }
            .chat-agent {
                background: rgba(16, 185, 129, 0.12);
                border: 1px solid rgba(16, 185, 129, 0.3);
                color: #10b981;
                align-self: flex-start;
                border-bottom-left-radius: 2px;
            }
            .chat-user {
                background: rgba(59, 130, 246, 0.15);
                border: 1px solid rgba(59, 130, 246, 0.3);
                color: #3b82f6;
                align-self: flex-end;
                border-bottom-right-radius: 2px;
            }
            .chat-system {
                background: rgba(255, 255, 255, 0.05);
                color: #888;
                align-self: center;
                text-align: center;
                font-size: 0.8rem;
                border-radius: 6px;
                padding: 4px 10px;
            }
            .pulse-ring {
                width: 65px;
                height: 65px;
                border-radius: 50%;
                background: #ef4444;
                margin: 0 auto;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7);
                transition: all 0.3s ease;
            }
            .pulse-active {
                background: #10b981 !important;
                animation: pulse 1.5s infinite;
            }
            .pulse-speaking {
                background: #f59e0b !important;
                animation: pulse-gold 1.5s infinite;
            }
            @keyframes pulse {
                0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
                70% { transform: scale(1); box-shadow: 0 0 0 15px rgba(16, 185, 129, 0); }
                100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
            }
            @keyframes pulse-gold {
                0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.7); }
                70% { transform: scale(1); box-shadow: 0 0 0 15px rgba(245, 158, 11, 0); }
                100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
            }
            .controls-panel {
                margin-top: 15px;
            }
            .btn {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                color: #fff;
                padding: 10px 20px;
                border-radius: 8px;
                cursor: pointer;
                font-weight: 600;
                transition: all 0.2s ease;
                margin: 5px;
            }
            .btn:hover {
                background: rgba(255,255,255,0.12);
            }
            .btn-hangup {
                background: #ef4444;
                border: none;
            }
            .btn-hangup:hover {
                background: #dc2626;
            }
            .input-fallback {
                margin-top: 15px;
                display: flex;
                gap: 5px;
            }
            .text-field {
                flex: 1;
                background: #090a0d;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 6px;
                padding: 8px 12px;
                color: white;
                font-family: inherit;
            }
            .text-field:focus {
                outline: 1px solid #10b981;
            }
            .status-banner {
                font-size: 0.85rem;
                font-weight: 500;
                color: #10b981;
                margin-bottom: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 6px;
            }
            .language-tag {
                font-size: 0.75rem;
                background: rgba(245, 158, 11, 0.15);
                color: #f59e0b;
                border: 1px solid rgba(245, 158, 11, 0.3);
                padding: 2px 6px;
                border-radius: 4px;
            }
        </style>
    </head>
    <body>
        <div class="phone-container">
            <div class="phone-header">☎️ Simulated Call Client</div>
            
            <div class="status-banner" id="status-banner">
                <span class="pulse-ring" style="width:10px; height:10px; background:#ef4444; display:inline-block; margin:0;" id="status-dot"></span>
                <span id="status-text">OFFLINE (Idle)</span>
                <span id="lang-tag" class="language-tag" style="display:none;">EN</span>
            </div>
            
            <div class="phone-screen" id="phone-screen">
                <div class="chat-bubble chat-system">Click Start Call to initiate simulation.</div>
            </div>
            
            <div class="controls-panel">
                <div class="pulse-ring" id="call-ring-btn" onclick="toggleCall()">
                    <span style="font-size: 24px;">📞</span>
                </div>
                <button class="btn btn-hangup" id="hangup-btn" onclick="hangupCall()" style="display:none;">Hang Up</button>
            </div>
            
            <div class="input-fallback" id="input-fallback" style="display:none;">
                <input type="text" class="text-field" id="text-input" placeholder="Type response..." onkeypress="handleKeyPress(event)">
                <button class="btn" onclick="sendTextInput()" style="margin:0; padding:8px 15px;">Send</button>
            </div>
        </div>

        <script>
            let isCallActive = false;
            const baseUrl = "BASE_URL_PLACEHOLDER";
            const screen = document.getElementById("phone-screen");
            const callRingBtn = document.getElementById("call-ring-btn");
            const hangupBtn = document.getElementById("hangup-btn");
            const inputFallback = document.getElementById("input-fallback");
            const statusText = document.getElementById("status-text");
            const statusDot = document.getElementById("status-dot");
            const langTag = document.getElementById("lang-tag");
            
            // Web Speech API interfaces
            let recognition;
            let currentUtterance = null;
            let silenceTimer = null;
            let isUserSpeaking = false;

            // Initialize Speech Recognition
            if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
                const SpeechReq = window.SpeechRecognition || window.webkitSpeechRecognition;
                recognition = new SpeechReq();
                recognition.continuous = true;
                recognition.interimResults = true;
                recognition.lang = 'en-IN'; // defaults to en-IN, supports mixed English/Tamil
                
                recognition.onstart = () => {
                    if (isCallActive) {
                        isUserSpeaking = true;
                        // Interruption Handling: If agent is speaking, stop speaking immediately!
                        if (window.speechSynthesis.speaking) {
                            window.speechSynthesis.cancel();
                            addBubble("System: Agent interrupted by your voice.", "chat-system");
                            statusText.innerText = "Interrupted Agent...";
                        }
                    }
                };

                recognition.onresult = (event) => {
                    clearTimeout(silenceTimer);
                    let finalTranscript = '';
                    let interimTranscript = '';

                    for (let i = event.resultIndex; i < event.results.length; ++i) {
                        if (event.results[i].isFinal) {
                            finalTranscript += event.results[i][0].transcript;
                        } else {
                            interimTranscript += event.results[i][0].transcript;
                        }
                    }

                    if (finalTranscript.trim()) {
                        statusText.innerText = "Listening...";
                        // Wait for 1.2s of silence before sending the response
                        silenceTimer = setTimeout(() => {
                            sendVoiceInput(finalTranscript);
                        }, 1200);
                    }
                };

                recognition.onerror = (e) => {
                    console.log("Speech recognition error:", e);
                };

                recognition.onend = () => {
                    if (isCallActive && !window.speechSynthesis.speaking) {
                        // Restart recognition to keep listening
                        try { recognition.start(); } catch(err) {}
                    }
                };
            }

            function addBubble(text, className) {
                const bubble = document.createElement("div");
                bubble.className = `chat-bubble ${className}`;
                bubble.innerText = text;
                screen.appendChild(bubble);
                screen.scrollTop = screen.scrollHeight;
            }

            function speakText(text, callback) {
                // Cancel any ongoing speech
                window.speechSynthesis.cancel();
                
                if (!text) {
                    if (callback) callback();
                    return;
                }

                // Temporary stop listening to avoid hearing ourselves
                if (recognition) {
                    try { recognition.stop(); } catch(e){}
                }

                currentUtterance = new SpeechSynthesisUtterance(text);
                
                // Detect language script if Tamil
                if (/[\\u0B80-\\u0BFF]/.test(text)) {
                    currentUtterance.lang = "ta-IN";
                } else {
                    currentUtterance.lang = "en-IN";
                }

                currentUtterance.onstart = () => {
                    statusText.innerText = "AI Agent Speaking...";
                    statusDot.style.background = "#f59e0b";
                    callRingBtn.className = "pulse-ring pulse-speaking";
                };

                currentUtterance.onend = () => {
                    statusText.innerText = "Listening...";
                    statusDot.style.background = "#10b981";
                    callRingBtn.className = "pulse-ring pulse-active";
                    if (callback) callback();
                    
                    // Restart recognition to listen to customer response
                    if (isCallActive && recognition) {
                        try { recognition.start(); } catch(e){}
                    }
                };

                currentUtterance.onerror = (e) => {
                    console.log("SpeechSynthesis error:", e);
                    statusText.innerText = "Listening...";
                    statusDot.style.background = "#10b981";
                    callRingBtn.className = "pulse-ring pulse-active";
                    if (recognition && isCallActive) {
                        try { recognition.start(); } catch(err){}
                    }
                };

                window.speechSynthesis.speak(currentUtterance);
            }

            function toggleCall() {
                if (!isCallActive) {
                    startCall();
                } else {
                    hangupCall();
                }
            }

            function startCall() {
                screen.innerHTML = "";
                addBubble("System: Dialing and routing call...", "chat-system");
                
                fetch(`${baseUrl}/api/call/start`, { method: "POST" })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "transferred") {
                            addBubble("Connecting to Human Representative...", "chat-agent");
                            speakText(data.response_text);
                            isCallActive = false;
                            statusText.innerText = "Routed to Human Agent";
                            statusDot.style.background = "#3b82f6";
                            return;
                        }

                        isCallActive = true;
                        callRingBtn.style.display = "none";
                        hangupBtn.style.display = "inline-block";
                        inputFallback.style.display = "flex";
                        statusDot.style.background = "#10b981";
                        statusText.innerText = "AI Receptionist Active";
                        
                        addBubble(`Agent: ${data.response_text}`, "chat-agent");
                        speakText(data.response_text);
                    })
                    .catch(err => {
                        console.error(err);
                        addBubble("System: Connection failed. Is backend running?", "chat-system");
                    });
            }

            function sendVoiceInput(transcript) {
                addBubble(`You: ${transcript}`, "chat-user");
                processInput(transcript);
            }

            function sendTextInput() {
                const textInput = document.getElementById("text-input");
                const val = textInput.value.trim();
                if (!val) return;
                
                // Interruption check: If user types while agent is speaking, cancel agent speech
                if (window.speechSynthesis.speaking) {
                    window.speechSynthesis.cancel();
                }

                addBubble(`You: ${val}`, "chat-user");
                textInput.value = "";
                processInput(val);
            }

            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendTextInput();
                }
            }

            function processInput(inputText) {
                statusText.innerText = "Agent Thinking...";
                
                fetch(`${baseUrl}/api/call/respond`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ user_input: inputText })
                })
                .then(res => res.json())
                .then(data => {
                    addBubble(`Agent: ${data.response_text}`, "chat-agent");
                    
                    // Show detected language
                    if (data.detected_language) {
                        langTag.style.display = "inline-block";
                        langTag.innerText = data.detected_language.toUpperCase();
                    }

                    if (data.status === "ended") {
                        speakText(data.response_text, () => {
                            setTimeout(() => {
                                cleanUpCallUI();
                                addBubble("Call finished. Session context cleared.", "chat-system");
                            }, 500);
                        });
                    } else {
                        speakText(data.response_text);
                    }
                })
                .catch(err => {
                    console.error(err);
                    addBubble("System: Failed to reach LLM router.", "chat-system");
                });
            }

            function hangupCall() {
                if (!isCallActive) return;
                
                window.speechSynthesis.cancel();
                if (recognition) {
                    try { recognition.stop(); } catch(e){}
                }

                fetch(`${baseUrl}/api/call/end`, { method: "POST" })
                    .then(res => res.json())
                    .then(() => {
                        cleanUpCallUI();
                        addBubble("System: Call ended by user. Context cleared.", "chat-system");
                    })
                    .catch(err => {
                        console.error(err);
                        cleanUpCallUI();
                    });
            }

            function cleanUpCallUI() {
                isCallActive = false;
                callRingBtn.style.display = "flex";
                callRingBtn.className = "pulse-ring";
                hangupBtn.style.display = "none";
                inputFallback.style.display = "none";
                statusText.innerText = "OFFLINE (Idle)";
                statusDot.style.background = "#ef4444";
                langTag.style.display = "none";
            }
        </script>
    </body>
    </html>
    """.replace("BASE_URL_PLACEHOLDER", BASE_URL)
    
    components.html(phone_html_code, height=500, scrolling=False)
    
    # Render the Architecture Pipeline steps underneath the phone
    st.markdown('<div class="card-title">🤖 Active Agent Architecture</div>', unsafe_allow_html=True)
    pipeline_placeholder = st.empty()

with col_right:
    memory_placeholder = st.empty()
    dashboard_placeholder = st.empty()

# Auto-updating Fragment for Real-time metrics, pipeline stages, and summary dashboard
@st.fragment(run_every=1.0)
def live_data_fragment():
    active_step = "idle"
    context_data = {"name": "", "phone": "", "purpose": "", "priority": "", "callback_time": ""}
    summaries = []
    
    if backend_healthy:
        try:
            state_resp = requests.get(f"{BASE_URL}/api/call/state", timeout=0.5)
            if state_resp.status_code == 200:
                state_json = state_resp.json()
                active_step = state_json.get("current_step", "idle")
                context_data = state_json.get("call_context", {})
                
            sum_resp = requests.get(f"{BASE_URL}/api/call/summaries", timeout=0.5)
            if sum_resp.status_code == 200:
                summaries = sum_resp.json()
        except Exception:
            pass

    # Update pipeline placeholder
    with pipeline_placeholder.container():
        st.html(f'<div class="step-box {"step-active" if active_step in ["collecting_details", "processing_input", "summary_generation", "send_summary", "end_call"] else ""}">📞 Customer Calls</div>')
        st.html(f'<div class="step-box {"step-active" if active_step != "idle" else ""}">🔄 Availability Checker ({ "Busy -> AI Routing" if not human_available else "Available -> Human" })</div>')
        
        if human_available:
            st.html(f'<div class="step-box step-inactive-human">👤 Human Agent (Call Route)</div>')
        else:
            st.html(f'<div class="step-box {"step-active" if active_step in ["collecting_details", "processing_input", "summary_generation", "send_summary"] else ""}">🤖 AI Agent Activates</div>')
            st.html(f'<div class="step-box {"step-active" if active_step == "processing_input" else ""}">🎙️ Google Speech-to-Text V2 / Live Mic</div>')
            st.html(f'<div class="step-box {"step-active" if active_step == "processing_input" else ""}">🧠 Gemini 2.5 Flash</div>')
            st.html(f'<div class="step-box {"step-active" if active_step in ["collecting_details", "processing_input", "summary_generation"] else ""}">📥 Live Memory Buffer (In-Memory Dictionary)</div>')
            st.html(f'<div class="step-box {"step-active" if active_step == "summary_generation" else ""}">📝 Summary Generation</div>')
            st.html(f'<div class="step-box {"step-active" if active_step == "send_summary" else ""}">📥 Send Summary To Agent Dashboard</div>')
            st.html(f'<div class="step-box {"step-active" if active_step == "end_call" else ""}">❌ End Call & Memory Flush</div>')

    # Update volatile memory placeholder
    with memory_placeholder.container():
        st.html('<div class="card-title">🧠 In-Memory Python Dictionary (call_context)</div>')
        
        is_context_empty = all(not v for v in context_data.values())
        
        # Formulate HTML table for memory representation
        memory_html = """
        <table style="width:100%; border-collapse: collapse;">
            <thead>
                <tr style="border-bottom: 2px solid rgba(255,255,255,0.1); text-align: left;">
                    <th style="padding: 10px 5px; color: #6c7d93;">Context Field</th>
                    <th style="padding: 10px 5px; color: #6c7d93;">Runtime Value</th>
                </tr>
            </thead>
            <tbody>
        """
        
        for k in ["name", "phone", "purpose", "priority", "callback_time"]:
            val = context_data.get(k, "")
            val_display = ""
            if val:
                val_display = f'<span style="color: #10b981; font-weight: bold; font-family: monospace;">{val}</span>'
            else:
                val_display = '<span style="color: rgba(255, 255, 255, 0.2); font-style: italic;">&lt;empty_slot&gt;</span>'
                
            memory_html += f"""
                <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                    <td style="padding: 12px 5px; font-weight: 600; color: #a0aec0;">{k.upper()}</td>
                    <td style="padding: 12px 5px;">{val_display}</td>
                </tr>
            """
            
        memory_html += "</tbody></table>"
        
        st.html(f'<div style="background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.07); border-radius: 16px; padding: 20px; margin-bottom: 20px; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2); backdrop-filter: blur(8px);">{memory_html}</div>')
        
        if is_context_empty:
            st.info("💡 Memory state is currently EMPTY. Start a call to see context slots fill up dynamically.")

    # Update dashboard placeholder
    with dashboard_placeholder.container():
        st.html('<div class="card-title">📨 Human Agent Dashboard (Callback Logs)</div>')
        
        if not summaries:
            st.info("No callbacks received yet. Dispatched summaries from completed AI Agent calls will display here in real-time.")
        else:
            for i, sum_item in enumerate(reversed(summaries)):
                priority = sum_item.get("priority", "MEDIUM").upper()
                
                # Priority indicator style
                p_style = "background: rgba(249, 115, 22, 0.2); color: #f97316; border: 1px solid #f97316; padding: 2px 8px; border-radius: 4px; font-weight: 600; font-size: 0.8rem;"
                border_color = "#f97316"
                
                if priority == "HIGH":
                    p_style = "background: rgba(239, 68, 68, 0.2); color: #ef4444; border: 1px solid #ef4444; padding: 2px 8px; border-radius: 4px; font-weight: 600; font-size: 0.8rem;"
                    border_color = "#ef4444"
                elif priority == "LOW":
                    p_style = "background: rgba(59, 130, 246, 0.2); color: #3b82f6; border: 1px solid #3b82f6; padding: 2px 8px; border-radius: 4px; font-weight: 600; font-size: 0.8rem;"
                    border_color = "#3b82f6"
                    
                st.html(f"""
                <div style="background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.07); border-radius: 16px; padding: 20px; margin-bottom: 12px; border-left: 4px solid {border_color}; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2); backdrop-filter: blur(8px);">
                    <div style="display:flex; justify-content:between; align-items:center; width:100%; margin-bottom: 8px;">
                        <strong style="font-size:1.05rem; color:#fff;">👤 {sum_item.get('name')}</strong>
                        <span style="{p_style}; margin-left: auto;">{priority}</span>
                    </div>
                    <div style="font-size:0.9rem; color:#a0aec0; margin-bottom: 6px;">
                        📞 <b>Phone:</b> {sum_item.get('phone')} &nbsp;|&nbsp; 
                        ⏰ <b>Callback:</b> {sum_item.get('callback_time')} &nbsp;|&nbsp; 
                        🎯 <b>Purpose:</b> {sum_item.get('purpose')}
                    </div>
                    <div style="font-size:0.9rem; background:rgba(0,0,0,0.2); padding: 8px; border-radius:6px; border:1px solid rgba(255,255,255,0.03); color:#e2e8f0; line-height: 1.4;">
                        📝 {sum_item.get('summary')}
                    </div>
                </div>
                """)

# Run live data rendering
live_data_fragment()
