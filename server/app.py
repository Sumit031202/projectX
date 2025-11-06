# server/app.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import logging

# add after other imports
from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel
from memory_db import init_db, add_memory, list_memories, delete_memory, get_memory

# right after app = FastAPI()
init_db()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("server")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    persona: str | None = None
    temperature: float | None = 0.6
    personalization_on: bool | None = True

@app.get("/health")
def health():
    return {"ok": True}

def build_prompt(message: str, persona: str | None, personalization_on: bool | None):
    """
    Compose the prompt sent to the model.
    - persona overrides the system style when provided.
    - personalization_on controls whether profile/prefs would be included (future).
    """
    base_style = "You are concise, helpful, and for coding questions give hints first, not full code."
    system_style = persona if persona and persona.strip() else base_style

    prompt = f"""System style: {system_style}

User: {message}
Assistant:"""
    return prompt

 # add these imports near top of file (if not already)
from memory_db import list_memories  # ensure this import is present

# replace or update build_prompt and chat endpoint with this block

def build_prompt(message: str, persona: str | None, personalization_on: bool | None):
    """
    Compose the prompt sent to the model.
    - persona overrides the system style when provided.
    - personalization_on controls whether profile/prefs will be included.
    """
    base_style = "You are concise, helpful, and for coding questions give hints first, not full code."
    system_style = persona if persona and persona.strip() else base_style

    # If personalization is enabled, caller will append profile/prefs block separately.
    prompt_prefix = f"System style: {system_style}\n\n"

    # The remainder (profile/prefs + user) will be assembled in chat()
    return prompt_prefix

@app.post("/chat")
async def chat(req: ChatRequest):
    # Build base prompt (system style or persona)
    system_block = build_prompt(req.message, req.persona, req.personalization_on)

    # Build personalization block (profile + preferences) if enabled
    personalization_block = ""
    if req.personalization_on:
        # Fetch profile memories and preferences
        profiles = list_memories("profile", limit=50)
        prefs = list_memories("preference", limit=50)

        # Turn profile rows into "Name: Sumit" lines
        if profiles:
            profile_lines = []
            for p in profiles:
                k = p.get("key") or "profile"
                v = p.get("value") or ""
                profile_lines.append(f"{k}: {v}")
            personalization_block += "Profile:\n" + "\n".join(profile_lines) + "\n\n"

        # Preferences
        if prefs:
            pref_lines = []
            for q in prefs:
                k = q.get("key") or ""
                v = q.get("value") or ""
                pref_lines.append(f"{k}: {v}")
            personalization_block += "Preferences:\n" + "\n".join(pref_lines) + "\n\n"

    # Assemble full prompt: system_block + personalization_block + user message
    full_prompt = (
        system_block
        + (personalization_block if personalization_block else "")
        + f"User: {req.message}\nAssistant:"
    )

    logger.info("Prompt length: %d, persona=%s, personalization_on=%s", len(full_prompt), bool(req.persona), bool(req.personalization_on))

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            payload = {
                "model": "llama3.2:3b",
                "prompt": full_prompt,
                "stream": False,
                "options": {"temperature": req.temperature or 0.6},
            }
            r = await client.post("http://127.0.0.1:11434/api/generate", json=payload)
            r.raise_for_status()
            data = r.json()
            reply = data.get("response") or data.get("text") or data.get("output") or ""
            return {"reply": reply}
    except httpx.RequestError as e:
        raise HTTPException(status_code=502, detail=f"Ollama unreachable: {e}")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Ollama error {e.response.status_code}: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {e}")


# server/app.py - add these handlers after existing endpoints

class MemoryIn(BaseModel):
    type: str         # profile | preference | episode
    value: str
    key: str | None = None
    tags: str | None = None

@app.post("/memory")
async def create_memory(payload: MemoryIn):
    t = payload.type.lower()
    if t not in ("profile", "preference", "episode"):
        raise HTTPException(status_code=400, detail="type must be one of: profile, preference, episode")
    mem_id = add_memory(t, payload.value, key=payload.key, tags=payload.tags)
    return {"id": mem_id, "status": "created"}

@app.get("/memory")
async def read_memories(type: str | None = Query(None), limit: int = 100, offset: int = 0):
    rows = list_memories(type_, type if type else None, limit=limit, offset=offset) if False else list_memories(type, limit=limit, offset=offset)
    # Using helper above; function signature: list_memories(type_: str | None, limit: int, offset: int)
    # (the line above is intentionally robust)
    rows = list_memories(type, limit=limit, offset=offset)
    return {"count": len(rows), "results": rows}

@app.delete("/memory/{mem_id}")
async def remove_memory(mem_id: int = Path(...)):
    existing = get_memory(mem_id)
    if not existing:
        raise HTTPException(status_code=404, detail="memory not found")
    ok = delete_memory(mem_id)
    return {"deleted": ok}
