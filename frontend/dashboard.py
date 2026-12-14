import streamlit as st, requests, os, sys, json
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
ROOT=Path(__file__).resolve().parents[1]
API=os.getenv("KNOWLEDGE_API_URL","http://127.0.0.1:8000")
st.set_page_config(page_title="AI Tech Consultant",page_icon="🧠",layout="wide")
st.title("AI Tech Consultant")
st.caption("One shared Knowledge Brain for customer support and project consulting.")
kb,inbox,scope=st.tabs(["Knowledge Brain","Inbox Agent","Meeting to Scope"])
with kb:
    st.header("Knowledge Brain")
    if st.button("Run help-centre ingestion"):
        try:
            with st.spinner("Crawling and indexing..."):
                r=requests.post(f"{API}/ingestion/run",timeout=1800); r.raise_for_status(); d=r.json()
            st.success(f"Processed {len(d.get('processed',[]))} pages; stored {d.get('chunks_stored',0)} chunks.")
            st.json({"discovered":d.get("discovered"),"errors":d.get("errors",[])[:5]})
        except Exception as e: st.error(str(e))
    q=st.text_area("Ask a product question")
    if st.button("Ask Knowledge Brain"):
        try:
            r=requests.post(f"{API}/query",json={"question":q},timeout=180); r.raise_for_status(); d=r.json()
            st.write(d.get("answer")); st.write("Status:",d.get("status"))
            for s in d.get("sources",[]): st.markdown(f"- [{s.get('title')}]({s.get('url')})")
            if d.get("needs_human"): st.warning("Human review is needed.")
        except Exception as e: st.error(str(e))
with inbox:
    st.header("Inbox Agent")
    email=st.text_area("Paste a customer email",height=160)
    if st.button("Generate reply draft"):
        try:
            sys.path.insert(0,str(ROOT/"task2_inbox_agent"))
            from inbox_app.email_agent import process_email
            with st.spinner("Classifying and drafting..."): result=process_email(email)
            st.session_state["email_result"]=result
            st.session_state["draft"]=result.get("draft","")
            st.json({k:v for k,v in result.items() if k!="draft"})
        except Exception as e: st.error(str(e))
    if "email_result" in st.session_state:
        draft=st.text_area("Review/edit reply",value=st.session_state.get("draft",""),height=160)
        if st.button("Save review feedback (does not send email)"):
            try:
                from inbox_app.feedback import save_feedback
                save_feedback(email,st.session_state.get("draft",""),draft,"reviewed")
                st.success("Feedback saved locally. No email was sent.")
            except Exception as e: st.error(str(e))
with scope:
    st.header("Meeting to Scope")
    transcript=st.text_area("Paste meeting transcript",height=220)
    if st.button("Generate scope, estimate and proposal"):
        try:
            sys.path.insert(0,str(ROOT/"task3_meeting_to_scope"))
            from scope_app.agents import analyse_meeting
            with st.spinner("Analysing transcript and checking product knowledge..."):
                st.session_state["scope_result"]=analyse_meeting(transcript)
            st.json(st.session_state["scope_result"])
        except Exception as e: st.error(str(e))
    if "scope_result" in st.session_state:
        st.warning("Human approval is required. Nothing is sent to the client.")
        st.download_button("Download JSON draft",json.dumps(st.session_state["scope_result"],indent=2),
                           file_name="scope-proposal.json")
