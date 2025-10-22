# app.py

import streamlit as st
import requests
import pandas as pd
import json

# --- Configuration ---
FASTAPI_URL = "http://127.0.0.1:8000/analyze_conversation/"

# --- Streamlit UI ---

st.set_page_config(layout="wide")
st.title("🗣️ AI Language Conversation Coach")
st.markdown("""
Upload an audio file of a two-person conversation (e.g., MP3, WAV, M4A). 
Our AI will transcribe the dialogue, identify grammatical errors, and provide feedback for each speaker.
""")

# File Uploader
uploaded_file = st.file_uploader(
    "Choose an audio file...", 
    type=["mp3", "wav", "m4a", "flac"]
)

if uploaded_file is not None:
    st.audio(uploaded_file, format='audio/wav')

    # Display a spinner while processing
    with st.spinner('Analyzing your conversation... This may take a moment.'):
        try:
            # Prepare the file for the POST request
            files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            
            # Send the request to the FastAPI backend
            response = requests.post(FASTAPI_URL, files=files, timeout=600) # 10 minute timeout

            if response.status_code == 200:
                # Get the JSON data from the response
                data = response.json()
                
                st.success("Analysis Complete!")
                st.balloons()

                # --- Display Results ---
                
                # Use columns for a better layout
                col1, col2 = st.columns(2)

                with col1:
                    st.header("📝 Conversation Transcript")
                    for line in data.get("full_transcript", []):
                        speaker = line.get('speaker')
                        text = line.get('text')
                        if speaker == "A":
                            st.markdown(f"**Speaker A:** {text}")
                        elif speaker == "B":
                            st.markdown(f"<p style='color: #2980B9;'><b>Speaker B:</b> {text}</p>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"**Unknown Speaker:** {text}")
                
                with col2:
                    st.header("💡 Feedback Summaries")
                    summaries = data.get("summaries", {})
                    if summaries:
                        st.subheader("For Speaker A:")
                        st.info(summaries.get("speaker_a_summary", "No summary available."))
                        
                        st.subheader("For Speaker B:")
                        st.info(summaries.get("speaker_b_summary", "No summary available."))
                    else:
                        st.write("No summaries were generated.")

                st.header("🧐 Detailed Error Analysis")
                errors = data.get("errors", [])
                if errors:
                    # Convert list of error dicts to a Pandas DataFrame for nice table display
                    df = pd.DataFrame(errors)
                    # Reorder columns for better readability
                    df = df[['speaker', 'original_text', 'corrected_text', 'error_type', 'explanation']]
                    df.rename(columns={
                        'speaker': 'Speaker',
                        'original_text': 'Original Text',
                        'corrected_text': 'Correction',
                        'error_type': 'Error Type',
                        'explanation': 'Explanation'
                    }, inplace=True)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.success("✅ Great job! No grammatical errors were found in the conversation.")
                
                # Allow user to see the raw JSON
                with st.expander("Show Raw JSON Output"):
                    st.json(data)

            else:
                st.error(f"Error from server: {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"Failed to connect to the analysis service. Is the backend running? Error: {e}")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")