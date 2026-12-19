Maintenance Memory Assistant

An AI assistant for plant maintenance engineers that remembers every machine fault, every fix that worked, and every fix that failed, so the same mistake is never repeated.

Built with Hindsight agent memory, Groq (openai/gpt-oss-120b) and Streamlit.

The problem

A conveyor motor starts vibrating. A generic AI suggests "re-grease the bearing and check alignment". But last year the plant already tried exactly that on a sister motor, and both failed. The real fix was replacing the bearing. A stateless assistant cannot know this.

How Hindsight memory is used
Hindsight operation	Where in the code	What it does
retain	agent.py (retain_text, log_outcome), seed_memory.py	Stores past incidents, including which actions WORKED or FAILED. Every new outcome logged in the app is retained too.
recall	agent.py (recall_history)	Before each diagnosis, searches memory for similar faults and assets.
reflect	agent.py (reflect_insights)	Reasons over the whole history to find patterns, such as repeat failures and common root causes.

Learning loop: diagnose, engineer acts, log outcome (retain), the next diagnosis recalls it and improves.

Demo

The Diagnose tab shows two answers side by side for the same fault:

Without memory: a generic checklist.
With Hindsight memory: cites past incidents (for example Motor M-12), skips fixes that failed before, and recommends what worked.

(Add screenshots here.)

Run it (Windows)
Get a Hindsight Cloud key at https://ui.hindsight.vectorize.io and a Groq key at https://groq.com
Copy .env.example to .env and fill in both keys.
Run:
.\run_app.bat

This creates the virtual environment, installs the libraries, loads 10 sample incidents into memory once, and opens the app at http://localhost:8501.

Project structure
agent.py             Hindsight retain/recall/reflect + Groq diagnosis
app.py               Streamlit interface
seed_memory.py       Loads sample incidents into memory
data/past_incidents.json   Realistic sample maintenance history
run_app.bat          One-command setup and launch
Links
Hindsight repo: https://github.com/vectorize-io/hindsight
Hindsight docs: https://hindsight.vectorize.io/
Agent memory explained: https://vectorize.io/what-is-agent-memory
