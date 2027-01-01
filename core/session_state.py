from typing import Any

import streamlit as st


def initialize_session() -> None:
    defaults: dict[str, Any] = {
        "user": None,
        "candidate_name": "",
        "target_role": "",
        "resume_text": "",
        "resume_summary": None,
        "resume_filename": "",
        "resume_upload_bytes": None,
        "questions": [],
        "questions_saved": False,
        "current_question": 0,
        "synced_transcripts": {},
        "transcript_synced": False,
        "beyond_presence_conversation_status": "",
        "beyond_presence_status_checked": False,
        "beyond_presence_status_error": "",
        "final_report_error": "",
        "answers": {},
        "session_id": None,
        "video_agent_id": None,
        "video_agent_url": "",
        "preparing_interview": False,
        "preparation_completed": {},
        "preparation_fingerprint": "",
        "preparation_error": "",
        "preparation_error_stage": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    st.session_state.pop("job_description", None)
