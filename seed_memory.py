"""Loads the past incidents into Hindsight. Runs once automatically."""
import json
import sys

import agent


def main():
    with open("data/past_incidents.json", encoding="utf-8") as f:
        incidents = json.load(f)
    print(f"Saving {len(incidents)} past incidents to Hindsight memory...")
    for i, inc in enumerate(incidents, 1):
        try:
            agent.retain_text(agent.incident_to_text(inc))
            print(f"  [{i}/{len(incidents)}] {inc['asset']} - saved")
        except Exception as e:
            print("[X] Failed:", e)
            print("    401 = wrong key, 402 = no credits (promo MEMHACK1218).")
            sys.exit(1)
    print("Done. Memory is processing in the background (about a minute).")


if __name__ == "__main__":
    main()
