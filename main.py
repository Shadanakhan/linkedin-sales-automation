from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import json, os
from apscheduler.schedulers.background import BackgroundScheduler

app = FastAPI(title="LinkedIn Sales Automation – Prototype")

# ---- CORS (frontend se connect hone ke liye) ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "storage.json"

# ---------------- Utilities -----------------
def load_db():
    if not os.path.exists(DB_FILE):
        save_db({"campaigns": [], "prospects": [], "messages": []})
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------------- Models --------------------
class Campaign(BaseModel):
    id: int = Field(default_factory=int)
    product: str
    target_industry: str
    roles: str
    company_size: str
    region: str
    goal: str
    brand_voice: str
    triggers: Optional[str] = ""

class Prospect(BaseModel):
    id: int = Field(default_factory=int)
    name: str
    title: str
    company: str
    profile_url: Optional[str] = ""
    matched_campaign_id: Optional[int] = None

class Message(BaseModel):
    id: int = Field(default_factory=int)
    prospect_id: int
    campaign_id: int
    type: str  # "connection" or "followup"
    text: str
    status: str = "draft"  # draft -> scheduled -> sent

# ------------- Simple rule-based "AI" message -------------
def make_message(name: str, title: str, company: str, product: str, brand_voice: str, goal: str):
    tone_map = {
        "formal": "I hope you're doing well.",
        "friendly": "Loved your recent work!",
        "enthusiastic": "Super excited to connect!",
    }
    tone = tone_map.get(brand_voice.lower(), "I hope you're doing well.")
    return (
        f"Hi {name}, {tone} I help teams like {company} with {product}. "
        f"Would you be open to a quick chat to {goal.lower()}?"
    )

# ------------- API Routes -------------------
@app.get("/")
def home():
    return {"message": "Backend is working!"}

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/campaigns")