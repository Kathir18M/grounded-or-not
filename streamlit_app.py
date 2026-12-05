"""Professional Streamlit interface for Grounded or Not."""

from __future__ import annotations

import streamlit as st

from src.checker import verify_answer


st.set_page_config(
    page_title="Grounded or Not | Answer Verification",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      .block-container { max-width: 1080px; padding-top: 2.5rem; padding-bottom: 3rem; }
      .hero { padding: 1.35rem 1.5rem; border: 1px solid #e3e8ef; border-radius: 16px;
        background: linear-gradient(135deg, #f7faff 0%, #ffffff 78%); margin-bottom: 1.5rem; }
      .hero p { color: #526174; margin-bottom: 0; }
      div[data-testid="stForm"] { border: 1px solid #e3e8ef; border-radius: 14px; padding: 1.15rem; }
      div.stButton > button, div[data-testid="stFormSubmitButton"] > button { border-radius: 9px; font-weight: 600; }
      @media (max-width: 700px) { .block-container { padding: 1rem 1rem 2rem; } .hero { padding: 1rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>Grounded or Not</h1>
      <p>Check whether each claim in an AI-generated answer is supported by your reference.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("verification_form"):
    reference_col, answer_col = st.columns(2, gap="large")
    with reference_col:
        reference = st.text_area(
            "Reference document",
            height=240,
            placeholder="Paste the policy, article, or other source text here...",
            help="The checker compares claims against this text.",
        )
    with answer_col:
        answer = st.text_area(
            "AI-generated answer",
            height=240,
            placeholder="Paste the answer you want to verify...",
            help="Each sentence is treated as a separate claim.",
        )
    submitted = st.form_submit_button("Verify answer", type="primary", use_container_width=True)

if submitted:
    if not reference.strip() or not answer.strip():
        st.warning("Enter both a reference document and an answer to run verification.")
    else:
        st.session_state["verification_results"] = verify_answer(reference, answer)

results = st.session_state.get("verification_results")
if results is not None:
    st.divider()
    st.subheader("Verification results")
    summary = results["summary"]
    metric_cols = st.columns(4)
    metric_cols[0].metric("Claims", summary["total"])
    metric_cols[1].metric("Supported", summary["supported"])
    metric_cols[2].metric("Partial", summary["partial"])
    metric_cols[3].metric("Unsupported", summary["unsupported"])

    verdict_styles = {
        "SUPPORTED": (st.success, "SUPPORTED"),
        "PARTIAL": (st.warning, "PARTIAL"),
        "UNSUPPORTED": (st.error, "UNSUPPORTED"),
    }
    for index, claim in enumerate(results["claims"], start=1):
        display, label = verdict_styles[claim["verdict"]]
        with st.container(border=True):
            st.markdown(f"**Claim {index}** · **{label}**")
            st.write(claim["claim"])
            display(claim["explanation"])
            if claim["evidence"]:
                with st.expander("Reference evidence"):
                    for evidence in claim["evidence"]:
                        st.write(f"> {evidence}")

    with st.expander("Structured JSON output"):
        st.json(results, expanded=True)

st.caption("Deterministic lexical checks only. Review the limitations in the README before relying on a verdict.")
