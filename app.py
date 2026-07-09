import streamlit as st
from langchain_ollama import ChatOllama
import requests
import re
from youtube_transcript_api import YouTubeTranscriptApi


# Initialize model
model = ChatOllama(model="llama3")

prompt = """You are a YouTube video summarizer. You will take the transcript text
and summarize the entire video, providing the important points
within 250 words. Please summarize this text: """

def extract_video_id(youtube_url):
    """Extract video ID from various YouTube URL formats"""
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11})(?:[?&]|$)',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'(?:youtu\.be\/)([0-9A-Za-z_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, youtube_url)
        if match:
            return match.group(1)
    return None

def extract_transcript_details(youtube_video_url):
    try:
        video_id = extract_video_id(youtube_video_url)
        if not video_id:
            raise ValueError("Could not extract video ID from URL")
            
        # Get transcript
        ytt_api = YouTubeTranscriptApi()

        transcript = ytt_api.fetch(video_id)
        
        # Combine all text parts
        transcript_text = " ".join([item.text for item in transcript])
        return transcript_text

    except Exception as e:
        st.error(f"Error extracting transcript: {e}")
        return None
    
def generate_summary(transcript_text, prompt):
    try:
        response = model.invoke(prompt + transcript_text)
        return response.content
    except Exception as e:
        st.error(f"Error generating summary: {e}")
        return None

# Main app
st.set_page_config(page_title="YouTube Transcript Summarizer", page_icon="📝")
st.title("📝 YouTube Transcript to Detailed Notes Converter")

youtube_link = st.text_input("Enter YouTube Video Link:", placeholder="https://www.youtube.com/watch?v=...")

if youtube_link:
    video_id = extract_video_id(youtube_link)
    if video_id:
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_container_width=True)
    else:
        st.warning("Invalid YouTube URL. Please check the link.")

if st.button("Get Detailed Notes", type="primary"):
    if not youtube_link:
        st.warning("Please enter a YouTube video link.")
    else:
        with st.spinner("Extracting transcript from YouTube..."):
            transcript_text = extract_transcript_details(youtube_link)

        if transcript_text:
            with st.spinner("Generating summary using AI..."):
                summary = generate_summary(transcript_text, prompt)
            
            if summary:
                st.markdown("## 📋 Detailed Notes:")
                st.write(summary)
                
                # Option to copy
                st.download_button(
                    label="Download Notes",
                    data=summary,
                    file_name="youtube_notes.txt",
                    mime="text/plain"
                )
        else:
            st.error("Failed to extract transcript. Please make sure the video has captions available.")