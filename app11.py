import streamlit as st
# from dotenv import load_dotenv
from langchain_ollama import ChatOllama

# load_dotenv() ##load all the nevironment variables
import os
# import google.generativeai as genai
from typing import Any, cast

from youtube_transcript_api import YouTubeTranscriptApi

# genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = ChatOllama(model="llama3")

prompt="""You are Yotube video summarizer. You will be taking the transcript text
and summarizing the entire video and providing the important summary in points
within 250 words. Please provide the summary of the text given here:  """


## getting the transcript data from yt videos
def extract_transcript_details(youtube_video_url):
    try:
        video_id=youtube_video_url.split("=")[1]
        
        # transcript_text=YouTubeTranscriptApi().get_transcript(video_id)

        # transcript = ""
        # for i in transcript_text:
        #     transcript += " " + i["text"]

        ytt_api = YouTubeTranscriptApi()

        transcript = ytt_api.fetch(video_id)

        transcript_text = " ".join([item.text for item in transcript])
        return transcript_text

    except Exception as e:
        raise e
    
## getting the summary based on Prompt from Google Gemini Pro
def generate_gemini_content(transcript_text,prompt):
    response=model.invoke(prompt+transcript_text)
    return response.text

st.title("YouTube Transcript to Detailed Notes Converter")
youtube_link = st.text_input("Enter YouTube Video Link:")

if youtube_link:
    video_id = youtube_link.split("=")[1]
    print(video_id)
    st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", width=True)

if st.button("Get Detailed Notes"):
    transcript_text=extract_transcript_details(youtube_link)

    if transcript_text:
        summary=generate_gemini_content(transcript_text,prompt)
        st.markdown("## Detailed Notes:")
        st.write(summary)




