# AI Interviewer

AI Interviewer is a Python and Streamlit application for practising a resume-aware
AI video interview. It uses Groq for resume analysis, question generation, answer
evaluation, and final reports. Beyond Presence provides the video avatar and
interview transcript.

## Features

- Premium responsive landing page with clearly labelled illustrative previews
- Responsive two-column sign-in and account-registration experience
- Dark/light theme switch shared across landing, authentication, and interview pages
- User registration, login, password hashing, logout, and user-owned sessions
- Combined candidate details and PDF/DOCX resume upload with size validation
- Retryable AI preparation screen with real resume, Groq, and Beyond Presence stages
- Resume evidence analysis and 6-8 resume-aware interview questions
- AI video interview flow with avatar-led questions in order
- Avatar-call transcript retrieval and speech-answer evaluation
- Five-dimension answer evaluation and overall score calculation
- Final report, question transcripts, corrections, gaps, resume tips, and roadmap
- Skipped-answer handling and Markdown report download

## Setup

1. Install Python 3.11 or newer.
2. From this project folder, install dependencies:

   `pip install -r requirements.txt`

3. Copy `.env.example` to `.env`.
4. Add your Groq API key. Groq is required for resume analysis and reports.
5. Create a Managed Agent in Beyond Presence Studio and configure its avatar,
   LLM, and voice.
6. Put its agent ID in `BEYOND_PRESENCE_AGENT_ID` and your API key in
   `BEYOND_PRESENCE_API_KEY`.
7. Start the application:

   `streamlit run app.py`

## Environment values

- `GROQ_API_KEY`: Required Groq API key.
- `GROQ_MODEL`: Configurable Groq chat model.
- `GROQ_TRANSCRIPTION_MODEL`: Optional Groq Whisper model setting; the live avatar
  interview uses Beyond Presence's conversation transcript.
- `BEYOND_PRESENCE_API_KEY`: Required to create a per-interview avatar agent and
  retrieve its transcript.
- `BEYOND_PRESENCE_AGENT_ID`: Required template Managed Agent ID. The app copies
  its avatar and voice-model configuration, then creates a session-specific agent
  whose greeting and instructions contain the generated question sequence.
- `BEYOND_PRESENCE_EMBED_URL`: Not needed; the app generates an interview-specific
  embed URL from the API-created agent.
- `MAX_RESUME_MB`: Resume upload limit. The default is 5 MB.

Do not commit `.env` or Streamlit secrets. Never put API keys in source code.

## Database

The application creates `ai_interviewer.db` locally with SQLite. Passwords are
stored as bcrypt hashes. Interview reports are associated with the signed-in
owner and cannot be opened through another user's account in the application.
Candidate details and resume upload are completed together; interview preparation
then runs as a temporary loading state before the live video interview begins.

## Beyond Presence and speech notes

The app creates a Beyond Presence Managed Agent for each interview. It passes
the ordered questions into the agent instructions, embeds that agent's live video
call, then fetches the completed conversation transcript from the Beyond Presence
API for evaluation. The microphone inside the avatar call captures the spoken
answers; no separate app microphone recorder is used. If agent creation or
transcript retrieval fails, the app shows a recovery message and does not switch
to a text interview.

## Resume privacy

Resume text and candidate transcripts may be sent to Groq and the selected avatar
providers. The application avoids logging private content and uses local SQLite
for records. Production deployments should add a documented retention and deletion
policy, secure storage, and HTTPS.

## Scoring

Each answer has five dimensions, each scored from 0 to 5. Question score is the
average of those dimensions. Overall score is:

`sum of question scores / (number of evaluated questions × 5) × 100`

Skipped or unavailable answers receive no score and are reported separately.
The result is practice feedback, not an objective hiring measure.

## Tests

Run:

`pytest -q`
