import os, requests, pandas as pd, streamlit as st
BASE = os.getenv("BACKEND_URL", "http://localhost:8000")
st.set_page_config(page_title="ACIS SOC Dashboard", layout="wide")
st.title("ACIS-MVP Autonomous Cyber Immune System")
def get(path):
    try: return requests.get(f"{BASE}/api{path}", timeout=3).json()
    except Exception as e: st.warning(f"backend unavailable: {e}"); return []
cols = st.columns(4)
incidents, sessions, events, responses = get("/incidents"), get("/sessions"), get("/events?limit=50"), get("/responses")
cols[0].metric("Incidents", len(incidents)); cols[1].metric("Sessions", len(sessions)); cols[2].metric("Events", len(events)); cols[3].metric("Responses", len(responses))
st.subheader("Open Incidents"); st.dataframe(pd.DataFrame(incidents), use_container_width=True)
st.subheader("Attacker Sessions"); st.dataframe(pd.DataFrame(sessions), use_container_width=True)
st.subheader("Recent Events"); st.dataframe(pd.DataFrame(events), use_container_width=True)
st.subheader("Generate Report")
incident_id = st.number_input("Incident ID", min_value=1, step=1)
if st.button("Generate Markdown Report"):
    r = requests.post(f"{BASE}/api/incidents/{incident_id}/reports?fmt=markdown", timeout=5)
    st.write(r.json())
