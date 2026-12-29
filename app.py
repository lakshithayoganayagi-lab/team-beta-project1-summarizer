import streamlit as st
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi
import trafilatura
import re

st.set_page_config(page_title="Team Beta - Summarizer", layout="wide")
st.title("📚 Multi-Source Content & Video Summarizer")
st.write("Team Beta: Lakshitha Yoganayagi, Deepasree, Vidhyadharan, Muthu Lavanya")

api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")
url = st.text_input("Paste YouTube URL or Article URL")

def get_youtube_id(url):
    match = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", url)
    return match.group(1) if match else None

def extract_text(url):
    video_id = get_youtube_id(url)
    if video_id:
        try:
            ytt = YouTubeTranscriptApi()
            transcript = ytt.fetch(video_id)
            return " ".join([x.text for x in transcript])
        except Exception as e:
            st.write("Real error:", e)
            return None
    else:
        downloaded = trafilatura.fetch_url(url)
        return trafilatura.extract(downloaded) if downloaded else None

if st.button("Generate Notes & Quiz"):
    if not api_key:
        st.error("First sidebar-la API Key podu")
    elif not url:
        st.error("URL paste pannu")
    else:
        with st.spinner("Content extract pandren..."):
            text = extract_text(url)

        if not text:
            st.error("Sorry, indha video-ku captions illa / article scrape panna mudiyala. Vera link try pannu.")
        else:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-2.5-flash-lite")
            text = text[:30000]  # long video-ku limit

            with st.spinner("AI notes ready pandradhu..."):
                notes = model.generate_content(f"""
                Indha content-la irundhu structured notes ready pannu:
                1. Title
                2. Short Summary (5 lines)
                3. Key Takeaways (bullet points)
                4. Section-wise Notes

                Content: {text}
                """).text

                quiz = model.generate_content(f"""
                Indha notes base panni 5 MCQ create pannu.
                Ovvoru question-kum 4 options, correct answer, chinna explanation kodu.

                Notes: {notes}
                """).text

            tab1, tab2 = st.tabs(["📝 Summary & Notes", "❓ Practice Quiz"])
            with tab1:
                st.markdown(notes)
                st.download_button("Download Notes", notes, file_name="notes.txt")
            with tab2:
                st.markdown(quiz)
