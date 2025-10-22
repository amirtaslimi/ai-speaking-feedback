# main.py

import os
import json
import torch
import whisperx
import requests ### CHANGED ###: Import requests library
from fastapi import FastAPI, UploadFile, File, HTTPException
# from openai import OpenAI ### CHANGED ###: Removed OpenAI library
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
# DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DEVICE = "cpu"
WHISPER_MODEL = "base.en" # or "large-v2", "base", etc.
BATCH_SIZE = 16 # Reduce if you have less VRAM
# COMPUTE_TYPE = "float16" if torch.cuda.is_available() else "int8"
COMPUTE_TYPE = "int8"
HF_TOKEN = os.getenv("HUGGING_FACE_TOKEN")

### CHANGED ###: New configuration for OpenRouter.ai
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# You can use any chat model from https://openrouter.ai/models
# For example: "openai/gpt-4o", "google/gemini-pro", "mistralai/mistral-7b-instruct"
LLM_MODEL = "moonshotai/kimi-k2:free" # Using a powerful model is recommended for reliable JSON output.
# Optional but recommended headers for OpenRouter
YOUR_APP_URL = "http://localhost:8000"
YOUR_APP_NAME = "Language Coach App"


# ### CHANGED ###: Removed OpenAI client initialization
# openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Initialize FastAPI app
app = FastAPI()


# --- Helper Functions ---

### CHANGED ###: This entire function is rewritten to use OpenRouter.ai
def get_llm_feedback(transcript_text: str):
    """Sends the transcript to an LLM via OpenRouter.ai to get feedback in a structured JSON format."""

    # This is the crucial prompt engineering part.
    # It remains the same as it's essential for getting the correct JSON structure.
    system_prompt = """
    You are an expert English language coach. You will be given a conversation transcript between two speakers, Speaker_A and Speaker_B.
    Your task is to analyze the transcript, identify grammatical errors, suggest corrections, and provide a brief summary of feedback for each speaker.

    The conversation transcript will be provided in the user message.

    You MUST provide your response as a single, valid JSON object with the following structure:
    {
      "errors": [
        {
          "speaker": "A or B",
          "original_text": "The phrase with the error.",
          "corrected_text": "The corrected phrase.",
          "error_type": "A category like 'Grammar', 'Verb Tense', 'Word Choice', etc.",
          "explanation": "A clear and simple explanation of the mistake and why the correction is better."
        }
      ],
      "summaries": {
        "speaker_a_summary": "A concise, encouraging summary of Speaker A's performance and key areas for improvement.",
        "speaker_b_summary": "A concise, encouraging summary of Speaker B's performance and key areas for improvement."
      }
    }

    If there are no errors in the conversation, return the "errors" list as an empty list: [].
    Do not include the full transcript in your response. Only provide the "errors" and "summaries" keys.
    """

    user_prompt = f"Please analyze the following conversation transcript:\n\n{transcript_text}"

    # Prepare the request for OpenRouter.ai API
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://your-app-name.com",  # Optional but recommended
        "X-Title": "MyApp - Chat Feature",            # Optional
        "Content-Type": "application/json"
    }

    data = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        # Note: OpenRouter passes 'response_format' to compatible models like OpenAI's.
        # This increases the likelihood of getting valid JSON.
        "response_format": {"type": "json_object"},
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        )
        # Raise an exception for bad status codes (4xx or 5xx)
        # response.raise_for_status()

        response_json = response.json()
        llm_output_string = response_json['choices'][0]['message']['content']
        
        # The API should return a JSON string, which we parse.
        return json.loads(llm_output_string)

    except requests.exceptions.RequestException as e:
        print(f"Error calling OpenRouter API: {e}")
        raise HTTPException(status_code=502, detail=f"Failed to connect to LLM service: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON from LLM response: {e}")
        raise HTTPException(status_code=500, detail="LLM returned invalid JSON format.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        # Log the full response for debugging if possible
        print(f"LLM Response Body: {response.text if 'response' in locals() else 'N/A'}")
        raise HTTPException(status_code=500, detail=f"Failed to get feedback from LLM: {e}")


# --- API Endpoint ---

@app.post("/analyze_conversation/")
async def analyze_conversation(file: UploadFile = File(...)):
    """
    This endpoint receives an audio file, transcribes it, diarizes it,
    and returns a full analysis including transcript, errors, and summaries.
    """
    ### CHANGED ###: Updated to check for the new API key
    if not HF_TOKEN:
        raise HTTPException(status_code=500, detail="Hugging Face token not found. Please set HUGGING_FACE_TOKEN in your .env file.")
    if not OPENROUTER_API_KEY:
        raise HTTPException(status_code=500, detail="OpenRouter API key not found. Please set OPENROUTER_API_KEY in your .env file.")

    # 1. Save temporary audio file
    temp_audio_path = f"temp_{file.filename}"
    with open(temp_audio_path, "wb") as buffer:
        buffer.write(await file.read())

    try:
        # 2. Load WhisperX model
        print("Loading WhisperX model...")
        model = whisperx.load_model(WHISPER_MODEL, DEVICE, compute_type=COMPUTE_TYPE)

        # 3. Transcribe audio
        print("Transcribing audio...")
        audio = whisperx.load_audio(temp_audio_path)
        result = model.transcribe(audio, batch_size=BATCH_SIZE)

        # 4. Diarize speakers
        print("Diarizing speakers...")
        # Note: The diarization model requires a Hugging Face token. Ensure it is valid.
        diarize_model = whisperx.diarize.DiarizationPipeline(use_auth_token=HF_TOKEN, device=DEVICE)
        diarize_segments = diarize_model(audio)
        
        # 5. Assign speakers to transcript segments
        result_with_speakers = whisperx.assign_word_speakers(diarize_segments, result)
        segments = result_with_speakers["segments"]

        # 6. Format the transcript for output and for the LLM
        full_transcript = []
        llm_input_transcript = ""
        # Simple mapping for 2 speakers. More complex logic may be needed for >2 speakers.
        speaker_map = {"SPEAKER_00": "A", "SPEAKER_01": "B"} 
        print(result)
        for segment in segments:
            speaker_label = speaker_map.get(segment.get("speaker", "UNKNOWN"), "UNKNOWN")
            text = segment["text"].strip()
            full_transcript.append({"speaker": speaker_label, "text": text})
            llm_input_transcript += f"Speaker_{speaker_label}: {text}\n"

        # 7. Get feedback from the LLM
        print("Getting feedback from LLM...")
        feedback = get_llm_feedback(llm_input_transcript)

        # 8. Combine results into the final JSON object
        final_output = {
            "full_transcript": full_transcript,
            "errors": feedback.get("errors", []),
            "summaries": feedback.get("summaries", {})
        }

        return final_output

    except Exception as e:
        # Raise a generic server error if anything goes wrong during processing
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up the temporary audio file
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)