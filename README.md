# 🎥 YouTube AI Learning Assistant

This project is a full-stack AI application that converts YouTube videos into structured learning material. Users paste a YouTube link, and the system automatically generates a summary, a learning roadmap, and flashcards for revision.

The entire project runs locally using free tools.

---

## 🚀 Features
- **Smart Link Support**: Accepts all YouTube formats (Shorts, Watch, Mobile).
- **Local Transcription**: Downloads and converts speech to text using OpenAI's Whisper.
- **AI-Powered Insights**: Uses Gemini AI to generate summaries, roadmaps, and flashcards.
- **Asynchronous Processing**: Handles long-running tasks using background jobs.
- **Interactive UI**: Clean and simple interface built with Streamlit.

## 🛠 Tech Stack
* **Python**: Core logic
* **FastAPI**: Backend API & job management
* **Streamlit**: Frontend UI
* **Whisper**: Local speech-to-text
* **Gemini AI**: Content generation
* **yt-dlp**: YouTube audio extraction
* **FFmpeg**: Audio processing

---

## ⚙️ How It Works
1.  **Submit**: User submits a YouTube link via the Streamlit frontend.
2.  **Download**: `yt-dlp` extracts the audio from the video.
3.  **Transcribe**: `Whisper` converts the audio file into a text transcript.
4.  **Generate**: The transcript is sent to `Gemini AI` to create learning content.
5.  **Display**: The frontend polls the backend and displays the final results.

---

## 📂 Project Structure
| File | Description |
| :--- | :--- |
| `main.py` | FastAPI backend and background job handling |
| `ai_service.py` | Gemini AI integration and prompt logic |
| `streamlit_app.py` | Streamlit frontend UI |
| `requirements.txt` | Python dependencies |

---

## 💻 Setup & Installation

### 1. Clone the repository
```bash
git clone [https://github.com/YOUR_USERNAME/Youtube_Summariser.git](https://github.com/YOUR_USERNAME/Youtube_Summariser.git)
cd Youtube_Summariser
```

### 2. Set up a virtual environment
```bash

python -m venv venv
# Windows
venv\Scripts\activate
```

```bash
# Mac/Linux
source venv/bin/activate

```
### 3. Install dependencies
```bash

pip install -r requirements.txt
```
### 4. Install FFmpeg
Ensure FFmpeg is installed and added to your system PATH.

### 5. Configure API Keys
Create a .env file in the root directory:

Code snippet
```bash
GEMINI_API_KEY=your_api_key_here
```
### 6. Run the Application
Start the Backend:

```bash

uvicorn main:app --reload
```
Start the Frontend:

```bash

streamlit run streamlit_app.py
```
📝 Notes
Processing Time: Long videos may take several minutes depending on your hardware.

Transcription: Clear spoken audio gives the best results.

Cost: Uses CPU-only Whisper and the Gemini free tier for a completely free experience.

🌟 Future Improvements
[ ] Export results as PDF or Markdown

[ ] Chapter-wise summaries

[ ] User accounts and history

[ ] Docker support

📄 License
This project is built for learning and educational purposes.
