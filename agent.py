"""Brain of the Maintenance Assistant: Hindsight memory + Groq LLM."""
import os
from datetime import date

from dotenv import load_dotenv

load_dotenv()

BANK_ID = "maintenance-agent"
HS_URL = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io")
MODEL = "openai/gpt-oss-120b"

_hs = None
_llm = None


def hindsight():
    global _hs
    if _hs is None:
        from hindsight_client import Hindsight
        _hs = Hindsight(base_url=HS_URL, api_key=os.getenv("HINDSIGHT_API_KEY"))
    return _hs


def llm():
    global _llm
    if _llm is None:
        from groq import Groq
        _llm = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return _llm


def ask_llm(system, user):
    r = llm().chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        max_tokens=900,
    )
    return r.choices[0].message.content.strip()


# ---------- MEMORY: RETAIN ----------
def incident_to_text(inc):
    lines = [f"On {inc['date']}, {inc['asset']} had this problem: {inc['symptom']}."]
    for action, result in inc["actions"]:
        lines.append(f"Action tried: {action}. Result: {result}.")
    lines.append(f"Root cause found: {inc['root_cause']}. "
                 f"Downtime was {inc['downtime_hours']} hours.")
    return " ".join(lines)


def retain_text(text):
    hindsight().retain(bank_id=BANK_ID, content=text)


def log_outcome(asset, symptom, action, worked, notes=""):
    result = "WORKED" if worked else "FAILED"
    text = (f"On {date.today().isoformat()}, {asset} had this problem: {symptom}. "
            f"Action tried: {action}. Result: {result}. {notes}")
    retain_text(text)
    return text


# ---------- MEMORY: RECALL ----------
def recall_history(asset, symptom, limit=8):
    result = hindsight().recall(bank_id=BANK_ID, query=f"{asset} {symptom}")
    return [r.text for r in result.results][:limit]


def reflect_insights(question):
    resp = hindsight().reflect(bank_id=BANK_ID, query=question)
    return getattr(resp, "text", None) or str(resp)


# ---------- DIAGNOSIS ----------
BASE = ("You are a senior industrial maintenance engineer assistant. "
        "Give a ranked inspection plan with at most 4 steps, each one line. Be concise.")


def diagnose_without_memory(asset, symptom):
    return ask_llm(BASE, f"Asset: {asset}\nSymptom: {symptom}")


def diagnose_with_memory(asset, symptom, history):
    memory = "\n".join(f"- {h}" for h in history) or "No relevant history."
    system = (BASE + " You also have this plant's maintenance history from memory. "
              "Cite the asset IDs and dates you rely on. Never recommend an action "
              "that history shows FAILED for the same problem. Prefer actions that "
              "WORKED. Start with one line: 'Memory says: ...'.")
    return ask_llm(system, f"Asset: {asset}\nSymptom: {symptom}\n\nMaintenance history:\n{memory}")
