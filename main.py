
# from fastapi import FastAPI, BackgroundTasks
# from pydantic import BaseModel
# import uuid
# import os
# import yt_dlp
# import whisper

# from ai_service import generate_learning_material

# app = FastAPI()

# # ------------------------------
# # GLOBALS
# # ------------------------------
# jobs = {}

# # Load Whisper once (IMPORTANT)
# whisper_model = whisper.load_model("base")

# # ------------------------------
# # REQUEST MODELS
# # ------------------------------
# class YouTubeRequest(BaseModel):
#     url: str


# class TranscriptRequest(BaseModel):
#     transcript: str


# # ------------------------------
# # CORE FUNCTIONS
# # ------------------------------
# def transcribe_youtube(url: str) -> str:
#     """
#     Downloads YouTube audio and transcribes it using Whisper
#     """
#     base_name = f"audio_{uuid.uuid4()}"
#     output_template = base_name + ".%(ext)s"

#     ydl_opts = {
#         "format": "bestaudio/best",
#         "outtmpl": output_template,
#         "postprocessors": [
#             {
#                 "key": "FFmpegExtractAudio",
#                 "preferredcodec": "mp3",
#                 "preferredquality": "192",
#             }
#         ],
#         "quiet": True,
#     }

#     # Download audio
#     with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#         ydl.download([url])

#     audio_file = base_name + ".mp3"

#     if not os.path.exists(audio_file):
#         raise RuntimeError("Audio file was not created by yt-dlp")

#     # Transcribe
#     result = whisper_model.transcribe(audio_file)
#     transcript = result["text"]

#     # Cleanup
#     os.remove(audio_file)

#     return transcript


# def process_youtube_job(job_id: str, url: str):
#     """
#     Background task:
#     YouTube → Whisper → Gemini
#     """
#     try:
#         print(f"Processing job {job_id}")

#         transcript = transcribe_youtube(url)
#         learning = generate_learning_material(transcript)

#         jobs[job_id] = {
#             "status": "completed",
#             "transcript": transcript,
#             "learning": learning,
#         }

#     except Exception as e:
#         jobs[job_id] = {
#             "status": "failed",
#             "error": str(e),
#         }


# # ------------------------------
# # API ENDPOINTS
# # ------------------------------
# @app.post("/youtube-transcribe")
# def youtube_transcribe(
#     request: YouTubeRequest,
#     background_tasks: BackgroundTasks,
# ):
#     job_id = str(uuid.uuid4())
#     jobs[job_id] = {"status": "processing"}

#     background_tasks.add_task(
#         process_youtube_job,
#         job_id,
#         request.url,
#     )

#     return {"job_id": job_id}


# @app.get("/job-status/{job_id}")
# def get_job_status(job_id: str):
#     return jobs.get(job_id, {"status": "not_found"})


# @app.post("/generate-learning")
# def generate_learning(request: TranscriptRequest):
#     """
#     Optional direct endpoint:
#     Transcript → Gemini
#     """
#     learning = generate_learning_material(request.transcript)
#     return {"learning": learning}


# @app.get("/")
# def root():
#     return {"status": "Backend running"}




from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import uuid
import os
import yt_dlp
import whisper

from urllib.parse import urlparse, parse_qs

from ai_service import generate_learning_material

app = FastAPI()

jobs = {}

whisper_model = whisper.load_model("base")

class YouTubeRequest(BaseModel):
    url: str

class TranscriptRequest(BaseModel):
    transcript: str


def normalize_youtube_url(url: str) -> str:
    """
    Accepts any YouTube URL format and returns:
    https://www.youtube.com/watch?v=VIDEO_ID
    """

    parsed = urlparse(url)

    if parsed.netloc in ["youtu.be", "www.youtu.be"]:
        video_id = parsed.path.lstrip("/")
        if not video_id:
            raise ValueError("Invalid YouTube URL")
        return f"https://www.youtube.com/watch?v={video_id}"

    if "youtube.com" in parsed.netloc:
        query = parse_qs(parsed.query)
        if "v" in query:
            video_id = query["v"][0]
            return f"https://www.youtube.com/watch?v={video_id}"

    raise ValueError("Unsupported YouTube URL format")



def transcribe_youtube(url: str) -> str:
    """
    Downloads YouTube audio and transcribes it using Whisper
    """
    base_name = f"audio_{uuid.uuid4()}"
    output_template = base_name + ".%(ext)s"

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    audio_file = base_name + ".mp3"

    if not os.path.exists(audio_file):
        raise RuntimeError("Audio file was not created or is empty")

    result = whisper_model.transcribe(audio_file)
    transcript = result["text"]

    os.remove(audio_file)

    return transcript


def process_youtube_job(job_id: str, url: str):
    """
    Background task:
    YouTube → Whisper → Gemini
    """
    try:
        print(f"Processing job {job_id}")

        clean_url = normalize_youtube_url(url)
        transcript = transcribe_youtube(clean_url)
        learning = generate_learning_material(transcript)

        jobs[job_id] = {
            "status": "completed",
            "transcript": transcript,
            "learning": learning,
        }

    except Exception as e:
        jobs[job_id] = {
            "status": "failed",
            "error": str(e),
        }



@app.post("/youtube-transcribe")
def youtube_transcribe(
    request: YouTubeRequest,
    background_tasks: BackgroundTasks,
):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {"status": "processing"}

    background_tasks.add_task(
        process_youtube_job,
        job_id,
        request.url,
    )

    return {"job_id": job_id}


@app.get("/job-status/{job_id}")
def get_job_status(job_id: str):
    return jobs.get(job_id, {"status": "not_found"})


@app.post("/generate-learning")
def generate_learning(request: TranscriptRequest):
    """
    Optional direct endpoint:
    Transcript → Gemini
    """
    learning = generate_learning_material(request.transcript)
    return {"learning": learning}


@app.get("/")
def root():
    return {"status": "Backend running"}
