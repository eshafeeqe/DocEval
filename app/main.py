import streamlit as st
from parser import parse_document
from evaluator import evaluate_quality
from database import init_db, save_evaluation, get_history
import json

st.set_page_config(page_title="Local DocEval", layout="wide")

# Initialize DB
init_db()

st.title("Local DocEval (MVP)")
st.caption("Privacy-first Document Evaluation with Docling")

# Tabs
tab1, tab2 = st.tabs(["Evaluator", "History"])

with tab1:
    # File Uploader
    uploaded_file = st.file_uploader("Upload a PDF Document", type=["pdf"])

    if uploaded_file is not None:
        st.info(f"Loaded: {uploaded_file.name}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Action")
            if st.button("Parse with Docling", type="primary"):
                with st.spinner("Processing..."):
                    result = parse_document(uploaded_file, uploaded_file.name)
                
                if result.get("status") == "success":
                    st.session_state['last_result'] = result
                    st.session_state['current_filename'] = uploaded_file.name
                    st.success(f"Parsing complete in {result.get('processing_time_sec', 0):.2f}s")
                else:
                    st.error(f"Error: {result.get('detail', 'Unknown error')}")
            
            # Judge Section
            if 'last_result' in st.session_state:
                st.divider()
                st.subheader("🤖 AI Judge")
                if st.button("Evaluate Quality"):
                    res = st.session_state['last_result']
                    md_text = res.get('content', {}).get('full_markdown', '')
                    
                    with st.spinner("Judging quality..."):
                        eval_res = evaluate_quality(md_text)
                    
                    st.session_state['last_eval'] = eval_res
                    
                    # Save to DB
                    save_evaluation(
                        filename=st.session_state.get('current_filename', 'unknown'),
                        parser_id=res.get('parser_id', 'unknown'),
                        proc_time=res.get('processing_time_sec', 0.0),
                        score=eval_res.get('score', 0),
                        reasoning=eval_res.get('reasoning', '')
                    )
                    st.toast("Evaluation saved to history!")

                if 'last_eval' in st.session_state:
                    e = st.session_state['last_eval']
                    score = e.get('score', 0)
                    st.metric("Quality Score", f"{score}/5")
                    st.write(f"**Reasoning:** {e.get('reasoning')}")

        # Display Results
        if 'last_result' in st.session_state:
            res = st.session_state['last_result']
            content = res.get('content', {})
            markdown_text = content.get('full_markdown', '')
            
            with col2:
                st.subheader("Extracted Markdown")
                st.text_area("Markdown Output", markdown_text, height=600)
                
                st.download_button(
                    label="Download Markdown",
                    data=markdown_text,
                    file_name=f"{st.session_state.get('current_filename', 'doc')}.md",
                    mime="text/markdown"
                )

with tab2:
    st.subheader("Evaluation History")
    history = get_history()
    if history:
        history_data = [
            {
                "Date": h.created_at,
                "File": h.filename,
                "Parser": h.parser_id,
                "Score": h.quality_score,
                "Reasoning": h.reasoning
            }
            for h in history
        ]
        st.dataframe(history_data, use_container_width=True)
    else:
        st.info("No history yet.")

