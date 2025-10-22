
# 🗣️ AI Conversation Language Coach

An intelligent web app that analyzes spoken English conversations between two speakers.  
It automatically **transcribes**, **separates speakers**, **detects grammatical errors**, and **gives personalized feedback** — helping users improve their English speaking skills.

Built with:
- 🎧 [WhisperX](https://github.com/m-bain/whisperX) for accurate transcription + speaker diarization  
- ⚡ [FastAPI](https://fastapi.tiangolo.com/) for backend processing  
- 🧠 [OpenRouter.ai](https://openrouter.ai/) for large language model (LLM) feedback  
- 💻 [Streamlit](https://streamlit.io/) for an interactive frontend interface  

---

## 🚀 Features

✅ **Upload Audio (MP3, WAV, M4A, FLAC)**  
✅ **Automatic Speech-to-Text using WhisperX**  
✅ **Speaker Diarization (Speaker A & Speaker B)**  
✅ **Grammar Error Detection and Correction**  
✅ **Detailed Explanations of Mistakes**  
✅ **Personalized Feedback Summaries per Speaker**  
✅ **Interactive UI with Transcripts and Feedback Tables**  

---

## 🧩 System Architecture

```

┌──────────────────┐        ┌──────────────────┐        ┌────────────────────┐
│  Streamlit Front │ ───▶ │   FastAPI Backend │ ───▶ │   OpenRouter LLM    │
│  (User Interface) │      │ (WhisperX + JSON) │      │ (Feedback Analysis) │
└──────────────────┘        └──────────────────┘        └────────────────────┘

````

---

## 🛠️ Installation

### 1️⃣ Clone this repository
```bash
git clone https://github.com/amirtaslimi/ai-speaking-feedback.git
cd ai-speaking-feedback
````

### 2️⃣ Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Create a `.env` file in the root directory

```env
HUGGING_FACE_TOKEN=your_huggingface_token
OPENROUTER_API_KEY=your_openrouter_api_key
```

---

## ▶️ Running the App

In one terminal, start the FastAPI backend:

```bash
uvicorn main:app --reload --port 8000
```

In another terminal, start the Streamlit frontend:

```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🧠 How It Works

1. **User uploads** a two-person conversation audio file.
2. The **FastAPI backend** uses WhisperX to transcribe and diarize the conversation.
3. The **LLM via OpenRouter** analyzes the text to:

   * Detect grammatical or fluency issues
   * Suggest corrections
   * Provide explanations and feedback summaries per speaker
4. **Streamlit frontend** displays:

   * The transcript
   * Per-speaker feedback
   * Detailed grammar error table

---

## 📦 Example Output


### 🎙️ Example Input (Conversation)

```
Speaker A: I go to the store yesterday to buy milk.
Speaker B: Oh nice. Did you found everything you need?
Speaker A: Yes, but the cashier was not very friendly.
Speaker B: Maybe she have bad day.
```

---

### 🧐 Detected Grammar & Language Errors

| Speaker | Original Text                            | Correction                                 | Error Type                       | Explanation                                                                                              |
| ------- | ---------------------------------------- | ------------------------------------------ | -------------------------------- | -------------------------------------------------------------------------------------------------------- |
| A       | I go to the store yesterday to buy milk. | I went to the store yesterday to buy milk. | Verb Tense                       | The action happened in the past, so 'go' should be 'went'.                                               |
| B       | Did you found everything you need?       | Did you find everything you needed?        | Verb Form / Tense                | 'Did' already marks past tense, so use 'find' instead of 'found'. Also, 'needed' keeps tense consistent. |
| B       | Maybe she have bad day.                  | Maybe she had a bad day.                   | Subject–Verb Agreement / Article | Use 'had' (past tense) and add 'a' before 'bad day'.                                                     |

---

### 💬 Personalized Feedback Summaries

#### 🗣️ Speaker A

> Speaker A communicates clearly and uses full sentences. However, there are recurring tense errors with past actions. Focus on using past tense forms (‘went’, ‘bought’) when describing completed events.

#### 🗣️ Speaker B

> Speaker B expresses ideas naturally but makes small grammatical mistakes with auxiliary verbs (‘Did you find’) and verb agreement (‘she had’). Keep practicing these basic grammar patterns to sound more fluent.

---

### ✅ Overall Result

* 3 grammar issues detected
* Clear communication overall
* Good sentence structure and vocabulary

---

## ⚙️ Configuration

You can adjust these in `main.py`:

| Setting         | Description                          | Default                   |
| --------------- | ------------------------------------ | ------------------------- |
| `WHISPER_MODEL` | WhisperX model for transcription     | `base.en`                 |
| `LLM_MODEL`     | OpenRouter LLM for analysis          | `moonshotai/kimi-k2:free` |
| `DEVICE`        | Computation device (`cuda` or `cpu`) | `auto`                    |
| `BATCH_SIZE`    | WhisperX batch size                  | `16`                      |

---

## 🧩 Requirements

* Python 3.9+
* FFmpeg installed
* Hugging Face account (for WhisperX diarization)
* OpenRouter API key (for LLM feedback)

---

## 📈 Future Improvements

* 🗣️ Support for more than two speakers
* 🌍 Multi-language support
* 🧬 Better LLM JSON validation and error recovery
* 🧑‍🏫 Option for pronunciation feedback
* ☁️ Cloud deployment (Streamlit Cloud, Hugging Face Spaces, or Docker)

---

## 🧑‍💻 Author

**Amir**
AI Developer & Researcher — working on educational AI applications using speech and vision technologies.
📧 Contact: [[amir.taslimi.2001@gmail.com](mailto:amir.taslimi.2001@gmail.com)]

---

## 💬 Acknowledgements

* [WhisperX](https://github.com/m-bain/whisperX)
* [FastAPI](https://fastapi.tiangolo.com/)
* [Streamlit](https://streamlit.io/)
* [OpenRouter.ai](https://openrouter.ai/)


