from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import json
import random
import os
import re
import asyncio
from dotenv import load_dotenv
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # for dev only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORDERS_FILE = os.path.join(BASE_DIR, "orders.json")
returnS_FILE = os.path.join(BASE_DIR, "returns.json")

# ---------- Normalization ----------

def normalize_order_id(order_id: str):
    if not order_id:
        return None
    order_id = order_id.upper()

    word_to_num = {
        "ZERO": '0', "ONE": '1', "TWO": '2',
        "THREE": '3', "FOUR": '4', "FIVE": '5',
        "SIX": '6', "SEVEN": '7', "EIGHT": '8',
        "NINE": '9',
    }

    # 1. Replace word numbers → digits
    def replace_words(match):
        return word_to_num[match.group(0)]

    cleaned = re.sub(r'\b(' + '|'.join(word_to_num.keys()) + r')\b', replace_words, order_id)

    # 2. Remove hyphens in sequences like O-R-D or 1-2-3
    cleaned = re.sub(r'(?<=\w)-(?=\w)', '', cleaned)

    # 3. Remove spaces and special chars
    cleaned = re.sub(r'[^A-Z0-9]', '', cleaned)

    # 4. Ensure it starts with ORD
    if not cleaned.startswith("ORD"):
        digits = ''.join(filter(str.isdigit, cleaned))
        if digits:
            cleaned = f"ORD{digits}"
        else:
            return None

    return cleaned

# ---------- Async File Helpers ----------

async def load_json(file_path):
    def _load():
        if not os.path.exists(file_path):
            return []
        with open(file_path, "r") as f:
            return json.load(f)

    return await asyncio.to_thread(_load)


async def save_json(file_path, data):
    def _save():
        with open(file_path, "w") as f:
            json.dump(data, f, indent=2)

    await asyncio.to_thread(_save)


# ---------- Core Helpers ----------

async def find_order(order_id):
    orders = await load_json(ORDERS_FILE)
    for o in orders:
        if normalize_order_id(o["order_id"]) == order_id:
            return o
    return None


async def find_return(order_id):
    returns = await load_json(returnS_FILE)
    for r in returns:
        if normalize_order_id(r["order_id"]) == order_id:
            return r
    return None


def get_return_status(order_date_str, return_window_days):
    order_date = datetime.strptime(order_date_str, "%Y-%m-%d")
    deadline = order_date + timedelta(days=return_window_days)
    now = datetime.now()

    if now <= deadline:
        return "within_window", deadline

    elif now <= deadline + timedelta(days=7):
        return "grace_period", deadline

    else:
        return "expired", deadline


# ---------- Endpoint 1: Get Order ----------

@app.post("/get-order")
async def get_order_details(data: dict):
    order_id = normalize_order_id(data.get("order_id"))

    if not order_id:
        return {"status": "not_found", "message": "Missing order_id"}

    order = await find_order(order_id)

    if not order:
        return {"status": "not_found", "message": "Order not found"}

    return {"status": "found", "order": order}


# ---------- Endpoint 2: Check return Status ----------

@app.post("/check-return")
async def check_return_status(data: dict):
    order_id = normalize_order_id(data.get("order_id"))

    if not order_id:
        return {"status": "rejected", "message": "Missing order_id"}

    existing_return = await find_return(order_id)
    if existing_return:
        return {
            "status": "already_returned",
            "return_id": existing_return["return_id"]
        }

    order = await find_order(order_id)
    if not order:
        return {"status": "rejected", "message": "Order not found"}

    return_window = order.get("return_window", 7)  # default fallback

    status, deadline = get_return_status(order["order_date"], return_window)

    if status == "within_window":
        return {
            "status": "approved",
            "amount": order["amount"],
            "return_deadline": deadline.strftime("%Y-%m-%d")
        }

    elif status == "grace_period":
        ticket_id = f"TKT-{random.randint(1000,9999)}"
        return {
            "status": "escalated",
            "ticket_id": ticket_id,
            "return_deadline": deadline.strftime("%Y-%m-%d"),
            "message": "Within grace period, requires manual review"
        }

    else:
        return {
            "status": "rejected",
            "message": "Return window expired",
            "return_deadline": deadline.strftime("%Y-%m-%d")
        }

# ---------- Endpoint 3: Process return ----------

@app.post("/process-return")
async def process_return(data: dict):
    order_id = normalize_order_id(data.get("order_id"))
    return_reason = data.get("reason", "not_provided")

    if not order_id:
        return {"status": "failed", "message": "Missing order_id"}

    existing_return = await find_return(order_id)
    if existing_return:
        return {"status": "failed", "message": "Order already returned"}

    order = await find_order(order_id)
    if not order:
        return {"status": "failed", "message": "Order not found"}

    return_window = order.get("return_window", 7)

    status, deadline = get_return_status(order["order_date"], return_window)

    if status == "expired":
        return {
            "status": "failed",
            "message": "Return window expired",
            "return_deadline": deadline.strftime("%Y-%m-%d")
        }

    elif status == "grace_period":
        return {
            "status": "failed",
            "message": "Requires manual approval before return"
        }

    # only allow return if within window
    return_id = f"REF-{random.randint(100,999)}"

    returns = await load_json(returnS_FILE)
    returns.append({
        "order_id": order_id,
        "return_id": return_id,
        "reason": return_reason
    })

    await save_json(returnS_FILE, returns)

    return {
        "status": "success",
        "return_id": return_id,
        "amount": order["amount"],
        "reason": return_reason
    }

# ---------- Endpoint 4: Fetch Orders ----------

@app.get("/orders")
async def get_orders():
    orders = await load_json(ORDERS_FILE)
    return {"orders": orders}

# ---------- Endpoint 5: Wrap-up the Caller ----------

@app.post("/start-call")
async def start_call(data: dict):
    order_id = data.get("order_id")

    BOLNA_API_KEY = os.getenv("BOLNA_API_KEY")
    BOLNA_AGENT_ID = os.getenv("BOLNA_AGENT_ID")

    url = "https://api.bolna.ai/call"

    payload = {
        "agent_id": BOLNA_AGENT_ID,
        "recipient_phone_number": "+919811663767",
        "user_data": {
            "variable1": "Requested call for order " + order_id,
        },
        "agent_data": { "voice_id": "Sam" }
    }
    headers = {
        "Authorization": f"Bearer { BOLNA_API_KEY }",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers)
    return response.json()