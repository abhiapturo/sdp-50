import json
import base64
import streamlit as st
from constraintsQuery import resourceParser, askStep, deriveStep

#stages show where we are in the process
#stage = upload: user uploads resources, writes prompt describing sample
#stage = questions: user fills in required values not in initial prompt
#stage = results: derived constraints are displayed to user

#always assign the upload stage first
if "stage" not in st.session_state:
    st.session_state.stage = "upload"

st.title("Bilayer Vesicle Constraint Derivation")

#upload stage
if st.session_state.stage == "upload":
    #create drop boxes for the SAXS data file and resources. Only PDFs are supported
    data_file = st.file_uploader("SAXS data file", type=["dat", "txt"])
    resources = st.file_uploader("Reference Resources", type=["pdf"], accept_multiple_files=True)
    
    #create text box for user to describe the sample. This is where they include all of their measured values
    description = st.text_area("Describe the sample. Include measured values relevant to self consistency constraints (lipids, concentration, temperature, etc).")

    if st.button("Next") and data_file:
        #parse and create a list of all the resources
        content = [resourceParser(source) for source in resources]

        #load and format the SAXS data file
        data = data_file.getvalue().decode("utf-8", errors="replace")

        #append the data file and the user's prompt to the list of resources
        content.append({"type": "text", "text": f"<data>\n\n{data}\n\n</data>"})
        content.append({"type": "text", "text": f"Sample Description: {description}\n"})
        
        #cache everything up to this point, since we add this to the next API call
        content[-1]["cache_control"] = {"type": "ephemeral", "ttl": "1h"}
        with st.spinner("Analyzing..."):
            st.session_state.userInfo = content #save the prompt so we can feed it back to claude. context is lost between API calls
            st.session_state.questions = askStep(content) #claude's response is stored here. should be a list of dictionaries, where each dictionary is a quesition

        #update the stage, and rerun
        st.session_state.stage = "questions"
        st.rerun()

#questions stage
elif st.session_state.stage == "questions":
    st.subheader("Required measured values")
    #create a list of questions the user must answer
    with st.form("answers"):
        #iterate through all questions
        for q in st.session_state.questions:
            q["value"] = st.text_input(f"{q['name']} ({q['symbol_latex']}, {q['units']})", value=q.get("value") or "", help=q["why_needed"], placeholder="unknown")
        
        submitted = st.form_submit_button("Next")
    
    if submitted:
        for q in st.session_state.questions:
            q["value"] = q["value"].strip() or "unknown"
        content = st.session_state.userInfo + [{"type": "text", "text": f"<known_values>\n\n{json.dumps(st.session_state.questions, indent=2)}\n\n</known_values>\n"}]
        
        with st.spinner("Deriving constraints..."):
            st.session_state.result = deriveStep(content)
        
        st.session_state.stage = "results"
        st.rerun()

elif st.session_state.stage == "results":
    st.markdown(st.session_state.result)
    if st.button("Return to start"):
        st.session_state.clear()
        st.rerun()

