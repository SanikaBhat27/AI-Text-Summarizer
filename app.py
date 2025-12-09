import streamlit as st
from transformers import pipeline
from gtts import gTTS
import tempfile
import PyPDF2

st.set_page_config(page_title="AI Text Summarizer", page_icon="📝", layout="wide")

# Load model only once
@st.cache_resource
def load_summarizer():
    return pipeline("summarization", model="t5-small")

summarizer = load_summarizer()

st.title("📝 AI Text Summarizer")

# Convert text to audio
def play_audio(text, key):
    tts = gTTS(text, lang="en")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        path = tmp.name
        tts.save(path)
        st.audio(path, format="audio/mp3")


# -------- Tabs ----------
tab_text, tab_file = st.tabs(["✏️ Text Input", "📄 File Upload (PDF/TXT)"])


# ===================  TAB 1: TEXT INPUT  ===================
with tab_text:
    st.subheader("Enter your text here:")
    text = st.text_area("", height=250, key="text_input")

    if st.button("Summarize Text", key="text_sum_btn"):
        if len(text.strip()) < 50:
            st.warning("Enter at least 50 characters for a good summary.")
        else:
            summary = summarizer(text, max_length=150, min_length=40, do_sample=False)[0]['summary_text']
            st.session_state['summary_text'] = summary      # store for audio playback
            st.subheader("📌 Summary:")
            st.write(summary)

    # Audio button (visible only if summary exists)
    if 'summary_text' in st.session_state:
        if st.button("🔊 Play Summary Audio", key="text_audio_btn"):
            play_audio(st.session_state['summary_text'], key="audio_text")



# ===================  TAB 2: FILE UPLOAD  ===================
with tab_file:
    st.subheader("Upload PDF or TXT file:")
    uploaded_file = st.file_uploader("Choose a file", type=["pdf", "txt"])

    extracted_text = ""

    if uploaded_file is not None:

        # Extract text
        if uploaded_file.name.endswith(".pdf"):
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    extracted_text += page_text + "\n"
        else:
            extracted_text = uploaded_file.read().decode("utf-8", errors="ignore")

        # Editable extracted text
        edited_text = st.text_area("Extracted text (you may edit):", extracted_text, height=250)

        if st.button("Summarize File", key="file_sum_btn"):
            if len(edited_text.strip()) < 50:
                st.warning("File content is too small, add more text.")
            else:
                summary = summarizer(edited_text, max_length=150, min_length=40, do_sample=False)[0]['summary_text']
                st.session_state['file_summary'] = summary
                st.subheader("📌 Summary:")
                st.write(summary)

        # Audio for file summary
        if 'file_summary' in st.session_state:
            if st.button("🔊 Play File Summary Audio", key="file_audio_btn"):
                play_audio(st.session_state['file_summary'], key="audio_file")

