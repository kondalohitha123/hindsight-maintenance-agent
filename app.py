import streamlit as st

import agent

st.set_page_config(page_title="Maintenance Memory Assistant", page_icon="🛠️", layout="wide")
st.title("🛠️ Maintenance Memory Assistant")
st.caption("An agent that remembers every fault, every fix that worked, and every fix that failed. Powered by Hindsight memory.")

tab1, tab2, tab3 = st.tabs(["1. Diagnose a fault", "2. Log what happened", "3. Plant insights"])

with tab1:
    st.write("Try the demo fault below, or type your own.")
    asset = st.text_input("Asset", "Conveyor Motor M-17")
    symptom = st.text_area("Symptom",
                           "Abnormal vibration at 2x running frequency, bearing temperature 80 C, grinding noise")
    if st.button("Diagnose", type="primary"):
        try:
            with st.spinner("Searching Hindsight memory and thinking..."):
                history = agent.recall_history(asset, symptom)
                plain = agent.diagnose_without_memory(asset, symptom)
                smart = agent.diagnose_with_memory(asset, symptom, history)
        except Exception as e:
            st.error(f"Something failed: {e}")
            st.stop()
        left, right = st.columns(2)
        with left:
            st.subheader("❌ Without memory")
            st.write(plain)
        with right:
            st.subheader("✅ With Hindsight memory")
            st.write(smart)
        with st.expander(f"What Hindsight recalled ({len(history)} memories)"):
            for h in history:
                st.markdown(f"- {h}")

with tab2:
    st.write("After the engineer acts, save the result. The next diagnosis will use it.")
    a2 = st.text_input("Asset ", "Conveyor Motor M-17")
    s2 = st.text_input("Symptom ", "Abnormal vibration at 2x running frequency, bearing temperature 80 C")
    act = st.text_input("Action tried", "Replaced drive-end bearing")
    worked = st.radio("Result", ["Worked", "Failed"], horizontal=True) == "Worked"
    notes = st.text_input("Notes (optional)", "")
    if st.button("Save to memory"):
        try:
            agent.log_outcome(a2, s2, act, worked, notes)
            st.success("Saved. Wait about 30 seconds, then diagnose again to see it learn.")
        except Exception as e:
            st.error(f"Could not save: {e}")

with tab3:
    q = st.text_input("Ask about patterns", "Which assets fail repeatedly and what is the common root cause?")
    if st.button("Reflect"):
        try:
            with st.spinner("Hindsight is reasoning over the plant history..."):
                st.write(agent.reflect_insights(q))
        except Exception as e:
            st.error(f"Something failed: {e}")
