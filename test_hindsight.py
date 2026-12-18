"""Step 1 test: proves Hindsight memory + Groq both work.

Story: a customer says their laptop is overheating, we store it in memory,
then show how the AI answers WITH vs WITHOUT that memory.
"""
import os
import sys
import time

from dotenv import load_dotenv

load_dotenv()

HS_KEY = os.getenv("HINDSIGHT_API_KEY", "")
GROQ_KEY = os.getenv("GROQ_API_KEY", "")
HS_URL = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io")
BANK_ID = "support-demo"
MODEL = "openai/gpt-oss-120b"


def check_key(name, value):
    if not value or "paste" in value.lower() or "your_" in value.lower():
        print(f"[X] {name} is missing in your .env file.")
        print("    Open .env, paste the key after the = sign, press Ctrl+S, run again.")
        return False
    print(f"[OK] {name} found (hidden for safety).")
    return True


def main():
    print("\n--- Checking keys ---")
    ok1 = check_key("HINDSIGHT_API_KEY", HS_KEY)
    ok2 = check_key("GROQ_API_KEY", GROQ_KEY)
    if not (ok1 and ok2):
        sys.exit(1)

    from groq import Groq
    from hindsight_client import Hindsight

    hs = Hindsight(base_url=HS_URL, api_key=HS_KEY)
    llm = Groq(api_key=GROQ_KEY)

    print("\n--- RETAIN: saving memories to Hindsight ---")
    memories = [
        "Customer Ravi Kumar reported his laptop is overheating.",
        "Support told Ravi to clean the cooling fan, but it did not fix the overheating.",
    ]
    for m in memories:
        try:
            hs.retain(bank_id=BANK_ID, content=m)
            print("Saved:", m)
        except Exception as e:
            print("[X] Could not save to Hindsight:", e)
            print("    401 = wrong key, 402 = no credits (add promo MEMHACK1218 in billing).")
            sys.exit(1)

    print("\n--- RECALL: searching memory (can take up to 40 seconds) ---")
    question = "My laptop is still overheating. What should I do?"
    recalled = []
    for attempt in range(8):
        try:
            result = hs.recall(bank_id=BANK_ID, query="Ravi laptop overheating")
            recalled = [r.text for r in result.results]
        except Exception as e:
            print("[X] Recall failed:", e)
            sys.exit(1)
        if recalled:
            break
        print(f"Memory still processing... retry {attempt + 1}/8")
        time.sleep(5)

    if not recalled:
        print("[!] No memories returned yet. Wait a minute and run again.")
        sys.exit(1)

    print("Hindsight remembered:")
    for t in recalled[:5]:
        print("  -", t)

    def ask(system):
        r = llm.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
            max_tokens=400,
        )
        return r.choices[0].message.content.strip()

    print("\n--- BEFORE: AI WITHOUT memory ---")
    print(ask("You are a laptop support agent. Be brief."))

    print("\n--- AFTER: AI WITH Hindsight memory ---")
    context = "\n".join(recalled[:5])
    print(ask("You are a laptop support agent. Be brief. "
              "Do not repeat solutions already tried. Customer history:\n" + context))

    print("\n=== SUCCESS: Hindsight + Groq both work. Ready for Step 3. ===")


if __name__ == "__main__":
    main()
