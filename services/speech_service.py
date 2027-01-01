from services.groq_service import transcribe_audio


def transcribe_response(audio_bytes: bytes, filename: str = "answer.wav") -> str:
    transcript = transcribe_audio(audio_bytes, filename)
    if not transcript:
        raise ValueError(
            "Speech transcription returned no text. Retry the audio response."
        )
    return transcript
