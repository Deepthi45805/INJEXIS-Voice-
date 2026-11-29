import streamlit as st

def render_voice_input():
    """Use browser speech recognition when available; retain a typed fallback."""
    try:
        from streamlit_mic_recorder import speech_to_text
        st.caption("Tap the microphone and speak a command. Browser microphone permission is required.")
        spoken = speech_to_text(language="en", start_prompt="🎙️ Start speaking",
                                stop_prompt="⏹️ Stop", just_once=True, key="injexis_voice")
        if spoken:
            return spoken
    except Exception:
        st.caption("Voice input component is unavailable in this browser. Use the command box.")
    return st.text_input("Or type a command", placeholder="Check this invoice for suspicious instructions")
