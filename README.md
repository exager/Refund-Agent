# 🤖 KartGo AI Return Assistant

## 🚀 Overview
KartGo AI Return Assistant is a full-stack AI-powered system that simulates a real-world e-commerce return workflow using a conversational voice/chat agent. The system integrates a frontend dashboard, a FastAPI backend, and an LLM-based agent (via Bolna) to deliver a seamless customer support experience.

The core principle of this system is **deterministic backend-driven logic**, ensuring zero hallucination while maintaining a natural conversational interface.

---

## 🎯 Core Features

### 🤖 AI Agent (Voice + Chat)
- Handles return requests conversationally
- Built using Bolna (GPT-4o mini)
- Natural, human-like interaction with structured tool calling

---

### 🔧 Tool Calling Architecture
Strict execution flow:
get_order_details → check_return_status → process_return

- Prevents LLM from making assumptions
- Ensures backend is the single source of truth

---

### 🧠 Backend-Driven Decision Making
All return logic is handled in backend:
- Approved → Return processed
- Rejected → Clear explanation with reason
- Escalated → Manual review + ticket generation

---

### ⏱️ Return Window + Grace Period Logic
- Each order has `return_window_days`
- Logic:
  - Within window → Approved
  - Within window + 7 days → Escalated (manual review)
  - Beyond → Rejected
- Ensures real-world business behavior

---

### 🪪 Order ID Normalization (Sanitization)
Handles real-world noisy input:

Examples:
- "ord 123"
- "ORD-123"
- "oRd_123"

Normalization:
- Removes spaces, hyphens, underscores
- Converts to uppercase
- Extracts digits if needed

### 📩 Mock Notification System
- Simulates SMS after return processing
- Helps demonstrate post-processing workflows

### 🌐 Frontend Dashboard
- Card-based UI for orders
- Dynamic data fetched from backend
- Image mapping per product
- "Need Help" → Chat / Call interaction

### 🔐 Secure API Handling
- Environment variables used for API keys
- No secrets exposed in frontend
- Backend acts as secure proxy


### 🔗 Ngrok Integration
- Used to expose local backend to internet
- Enables Bolna agent to call local APIs
- Essential for real-time demo/testing

## 🧱 Tech Stack

Frontend:
- HTML
- CSS
- JavaScript

Backend:
- FastAPI (Python, async)
- httpx (async API calls)

AI:
- Bolna (GPT-4o mini)

Data Storage:
- JSON (orders, returns)

Dev Tools:
- ngrok (tunneling)
- python-dotenv (env management)

---

## ⚙️ System Architecture

Frontend (UI)
   ↓
Backend (FastAPI)
   ↓
Tool APIs (Business Logic)
   ↓
Bolna Agent (LLM Interaction)

---

## 🔄 Workflow

1. User selects an order from dashboard
2. Clicks "Need Help"
3. Chooses Chat or Call
4. Agent collects intent (return)
5. Backend tools are triggered:
   - get_order_details
   - check_return_status
6. Based on response:
   - Approved → process_return
   - Rejected → explain reason
   - Escalated → create ticket
7. SMS confirmation simulated
8. Conversation ends cleanly

---

## 🧪 Methodologies Used

### 1. Backend-First Logic Design
- Eliminated LLM decision-making
- Ensured deterministic outcomes

### 2. Strict Tool Sequencing
- Forced execution order
- Prevented skipping of validation steps

### 3. Input Normalization
- Cleaned and standardized user inputs
- Reduced failure due to inconsistent formats

### 4. Sanitization Layer
- Removed invalid characters
- Prevented malformed inputs

### 5. Async Backend Design
- FastAPI async endpoints
- Non-blocking API handling

### 6. Environment Variable Security
- API keys stored in `.env`
- Loaded using python-dotenv
- Never exposed in frontend

### 7. Backend Proxy for External APIs
- Bolna API calls handled via backend
- Prevented key leakage
- Improved control and logging

### 8. Mock External Systems
- SMS simulation added
- Demonstrates extensibility

### 9. Graceful Failure Handling
- Limited retries for order ID
- Clear fallback responses
- Proper conversation closure

### 10. Local-to-Cloud Bridging (ngrok)
- Enabled webhook/API access
- Allowed real agent interaction during development


## ▶️ Running Locally

### Backend
```
uvicorn main:app --reload
```
### Frontend
```
cd frontend
python -m http.server 5500
```
### Ngrok (for agent integration)
```
ngrok http 8000
```
---

## 🔐 Environment Variables

Create `.env` file:

BOLNA_API_KEY=your_api_key
BOLNA_AGENT_ID=your_agent_id


## 📌 Future Improvements

- Replace JSON with database (PostgreSQL / MongoDB)
- Add real SMS provider (Twilio)
- Add authentication layer
- Improve agent context injection
- Add analytics & logging
- Add Logging for observability
- Integrate with Bolna tracing for proper configuring of agent
- Implement concrete tool calls to improve agent accountability
-  
---

## 🧠 Key Takeaway

This project demonstrates how to:
- Combine LLMs with deterministic backend systems
- Prevent hallucinations using tool-calling
- Build real-world AI workflows instead of demos
- Design scalable, secure AI-integrated applications

---
