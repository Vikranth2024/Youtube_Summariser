# import streamlit as st
# import requests

# BACKEND_URL = "http://127.0.0.1:8000"

# st.set_page_config(page_title="YT AI Learning Assistant", layout="wide")

# st.title("🎥 YouTube AI Learning Assistant")
# st.write("Paste a YouTube link and get a summary, roadmap, and flashcards.")

# youtube_url = st.text_input("📎 YouTube Video URL")

# if st.button("🚀 Generate Learning Material"):
#     if not youtube_url:
#         st.warning("Please enter a YouTube URL")
#     else:
#         with st.spinner("Processing video... This may take a minute"):
#             try:
#                 # 1️⃣ YouTube → Transcript
#                 yt_response = requests.post(
#                     f"{BACKEND_URL}/youtube-transcribe",
#                     json={"url": youtube_url},
#                     timeout=600
#                 )
#                 yt_response.raise_for_status()
#                 transcript = yt_response.json()["transcript"]

#                 # 2️⃣ Transcript → Learning Content
#                 learning_response = requests.post(
#                     f"{BACKEND_URL}/generate-learning",
#                     json={"transcript": transcript},
#                     timeout=600
#                 )
#                 learning_response.raise_for_status()
#                 data = learning_response.json()["learning"]

#                 st.success("Learning material generated!")

#                 # ===== SUMMARY =====
#                 st.header("📌 Summary")
#                 for point in data["summary"]:
#                     st.write("•", point)

#                 # ===== ROADMAP =====
#                 st.header("🗺️ Learning Roadmap")
#                 for step in data["roadmap"]:
#                     with st.expander(f"Step {step['step']}: {step['title']}"):
#                         st.write(step["description"])

#                 # ===== FLASHCARDS =====
#                 st.header("🧠 Flashcards")
#                 for card in data["flashcards"]:
#                     with st.expander(card["question"]):
#                         st.write(card["answer"])

#             except Exception as e:
#                 st.error(f"Something went wrong: {e}")


import streamlit as st
import requests
import time

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="YouTube AI Learning Assistant",
    layout="wide"
)

st.title("🎥 YouTube AI Learning Assistant")
st.write(
    "Paste a YouTube link and generate a **summary**, **learning roadmap**, "
    "and **flashcards** using AI."
)

# ---------- INPUT ----------
youtube_url = st.text_input(
    "📎 Enter YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

generate_btn = st.button("🚀 Generate Learning Material")

# ---------- ACTION ----------
if generate_btn:
    if not youtube_url.strip():
        st.warning("Please enter a valid YouTube URL.")
        st.stop()

    try:
        # STEP 1: Start background job
        with st.spinner("Starting AI pipeline..."):
            start_response = requests.post(
                f"{BACKEND_URL}/youtube-transcribe",
                json={"url": youtube_url},
                timeout=30
            )
            start_response.raise_for_status()
            job_id = start_response.json()["job_id"]

        st.success("Job started successfully!")
        st.info("⏳ This may take several minutes depending on video length.")

        status_placeholder = st.empty()

        # STEP 2: Poll job status
        while True:
            status_response = requests.get(
                f"{BACKEND_URL}/job-status/{job_id}",
                timeout=30
            )
            status_response.raise_for_status()
            status = status_response.json()

            if status["status"] == "completed":
                data = status["learning"]
                status_placeholder.success("✅ Learning material ready!")
                break

            elif status["status"] == "failed":
                status_placeholder.error("❌ Job failed")
                st.error(status.get("error", "Unknown error"))
                st.stop()

            else:
                status_placeholder.info("⏳ Processing video... please wait")
                time.sleep(5)

        # ---------- DISPLAY RESULTS ----------
        st.divider()

        # SUMMARY
        st.header("📌 Summary")
        for point in data["summary"]:
            st.write("•", point)

        # ROADMAP
        st.header("🗺️ Learning Roadmap")
        for step in data["roadmap"]:
            with st.expander(f"Step {step['step']}: {step['title']}"):
                st.write(step["description"])

        # FLASHCARDS
        st.header("🧠 Flashcards")
        for card in data["flashcards"]:
            with st.expander(card["question"]):
                st.write(card["answer"])

    except requests.exceptions.RequestException as e:
        st.error("❌ Backend connection failed.")
        st.code(str(e))
