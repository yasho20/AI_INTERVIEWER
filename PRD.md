Product Requirements Document (PRD)
AI Interviewer — Resume-Aware AI Video Interview Platform
Version: 1.1
Date: 31 December 2026
Project type: Final-year academic project
Primary language: Python
UI framework: Streamlit
LLM provider: Groq API
AI avatar provider: Beyond Presence  
Scope decision: This application supports ONLY an AI video interview. There is no text interview mode, no text interview page, and no option to switch to a text interview.

1. Product overview
1.1 Product summary
AI Interviewer is a Python application that allows candidates to practise job interviews through an AI-led video experience. The user signs in, enters their name and target job role, and uploads a resume in PDF format. The application extracts and analyses the resume, then generates interview questions based on the candidate's resume and target role using a Groq-hosted LLM.

The candidate starts an AI video interview in which a Beyond Presence avatar presents questions. The candidate responds using the configured audio/video response mechanism. Speech-to-text transcription, where supported by the selected integration, makes the candidate's spoken answer available to the evaluation service. Groq evaluates each answer and generates a final interview report.
1.2 Problem statement
Generic interview preparation resources do not always reflect the projects, skills, and experience in a candidate's resume or the role they are targeting. Candidates also need opportunities to practise answering questions in a realistic interview environment and receive actionable feedback.

AI Interviewer addresses this by combining resume-aware question generation, an AI video interviewer, LLM-based answer evaluation, and a detailed learning-oriented report.
1.3 Goals
- Provide user registration and login.
- Collect the candidate's name and target job role.
- Accept and process PDF and Microsoft Word (DOCX) resumes.
- Analyse resume skills, education, projects, and experience when present.
- Generate role-specific and resume-based interview questions using Groq.
- Conduct the interview through a Beyond Presence AI avatar.
- Capture the candidate's spoken responses using the supported integration.
- Evaluate answers using a consistent scoring rubric.
- Generate a detailed final AI interview report.
1.4 Out of scope
- A separate text interview mode or text interview page.
- A text/chat-based alternative for answering interview questions.
- Real recruitment decisions or employment guarantees.
- Personality, honesty, emotion, or appearance detection.
- Ranking candidates against other users.
- Claims that LLM-generated scores are an objective or certified measure of ability.
If the avatar service is unavailable, the application may show an error, retry, or allow the user to exit and resume later. It must not switch to a text interview.
2. Target user and user stories
Primary user: A student, fresher, internship applicant, or job seeker preparing for an interview.
- As a candidate, I want to sign in so that I can use the interview application.
- As a candidate, I want to enter my name and target role so that questions are relevant to my goal.
- As a candidate, I want to upload my PDF resume so that the AI can understand my skills and projects.
- As a candidate, I want an AI avatar to conduct my interview so that I can practise in a video-interview environment.
- As a candidate, I want the AI to evaluate my spoken answers so that I can understand how well I answered.
- As a candidate, I want a detailed report so that I know what to improve and what to study next.
3. End-to-end workflow
1. Welcome: The user opens the application.
2. Login / registration: The user authenticates.
3. Candidate details: The user enters their name and target job role. An optional job description may also be provided.
4. Resume upload: The user uploads a PDF resume.
5. Resume processing: Python validates the file and extracts its text.
6. Resume analysis: Groq analyses the extracted resume content and prepares a structured summary.
7. Question generation: Groq generates questions based on the resume and target role.
8. Interview preparation: The application shows that the AI video interview is ready and provides a Start Interview action.
9. AI video interview: The Beyond Presence avatar asks questions one at a time. The candidate answers using the configured microphone/audio response mechanism.
10. Speech capture and transcription: The selected speech-to-text service or supported integration converts the candidate's spoken response into text for evaluation, if this capability is available.
11. Answer evaluation: Groq evaluates each answer and returns structured scores and feedback.
12. Final report: The application calculates the overall score and generates the detailed AI interview report.
13. Completion: The candidate reviews the report and may start another AI video interview.
4. Functional requirements
Priority: P0 = must have for the first release; P1 = should have; P2 = future enhancement.
4.1 Authentication
ID	Requirement	Priority
FR-001	Provide user registration and login.	P0
FR-002	Validate required authentication fields.	P0
FR-003	Associate each interview session with its signed-in user.	P0
FR-004	Provide a logout action.	P1
FR-005	Support password reset if time permits.	P2
Acceptance criteria: Valid users can access the workflow. Invalid credentials are rejected. Users cannot access another user's interview reports.
4.2 Candidate details
ID	Requirement	Priority
FR-006	Ask for the candidate's name.	P0
FR-007	Ask for the target job role.	P0
FR-008	Allow an optional job description.	P1
FR-009	Prevent proceeding when required details are blank.	P0
4.3 Resume upload and processing
Supported resume formats: PDF (.pdf) and Microsoft Word (.docx). Legacy Word .doc files are not included in the first release unless added as a later enhancement.
ID	Requirement	Priority
FR-010	Accept PDF and DOCX resumes.	P0
FR-011	Reject unsupported file types other than PDF and DOCX.	P0
FR-012	Enforce a configurable file-size limit.	P0
FR-013	Extract readable text from PDF and DOCX files.	P0
FR-014	Identify skills, education, projects, experience, and certifications when present.	P0
FR-015	Show a helpful error for empty, unreadable, or scanned PDFs without extractable text, and for DOCX files with no readable text.	P0
FR-016	Allow the candidate to replace the resume before the interview starts.	P1
Suggested libraries: PyMuPDF or pypdf for PDF files, and python-docx for DOCX files. OCR may be added later for scanned PDFs.
4.4 Resume analysis and question generation using Groq
ID	Requirement	Priority
FR-017	Send relevant extracted resume content and target-role details to Groq.	P0
FR-018	Generate a structured resume summary.	P0
FR-019	Generate interview questions relevant to the target role.	P0
FR-020	Include questions about resume-listed skills and projects when supported by the resume.	P0
FR-021	Include a balanced mix of introduction, technical, project, role-related, and problem-solving questions.	P1
FR-022	Avoid substantially repeated questions in a session.	P1
FR-023	Validate generated output and handle malformed responses.	P0
The system must not invent candidate skills, projects, qualifications, or work experience. Generated questions should be grounded in the supplied resume and role information.
4.5 AI video interview using Beyond Presence
ID	Requirement	Priority
FR-024	Provide one interview experience: AI video interview.	P0
FR-025	Display the Beyond Presence AI interviewer avatar.	P0
FR-026	Present generated interview questions through the avatar experience.	P0
FR-027	Ask questions one at a time and maintain their sequence.	P0
FR-028	Capture the candidate's spoken response using the supported audio/video integration.	P0
FR-029	Associate each candidate response or transcript with the correct question.	P0
FR-030	Show interview progress to the candidate.	P1
FR-031	Handle avatar or connection failure without losing previously captured responses.	P1
FR-032	Explain camera and microphone permissions before the interview.	P1
Integration boundary and dependency

Beyond Presence is intended to provide the avatar/video experience. The Python application manages candidate details, interview questions, session state, answer records, evaluation, scoring, and report generation.

Before implementation, verify the current Beyond Presence product/API, account access, SDK, authentication requirements, streaming support, and supported interaction capabilities. Do not assume that avatar rendering automatically includes speech recognition, speech-to-text, text-to-speech, or two-way real-time conversation.

The candidate's spoken answer must be made available to Groq in a usable form. This may require a separate speech-to-text service or another supported integration. The exact implementation is an open technical dependency and must be confirmed before promising end-to-end voice interaction.

If Beyond Presence is unavailable, show a retry/recovery message or allow the user to exit. Do not provide a text interview alternative.
4.6 Answer evaluation using Groq LLM
ID	Requirement	Priority
FR-033	Evaluate each candidate response using Groq.	P0
FR-034	Evaluate technical correctness.	P0
FR-035	Evaluate answer relevance.	P0
FR-036	Evaluate communication clarity.	P0
FR-037	Evaluate completeness.	P0
FR-038	Evaluate problem-solving ability where relevant to the question.	P0
FR-039	Return question-wise scores and feedback.	P0
FR-040	Calculate an overall interview score.	P0
FR-041	Avoid evaluating appearance, accent, emotion, or protected personal characteristics.	P0
Scoring rubric

Each answer is scored from 0 to 5 on five dimensions:
1. Technical correctness: Are the concepts and explanations accurate?
2. Answer relevance: Does the response address the question and target role?
3. Communication clarity: Is the explanation understandable and organised?
4. Completeness: Does the response cover the important parts of the question?
5. Problem-solving ability: Where relevant, does the candidate show logical reasoning and a suitable approach?
A question's score can be calculated as the average of its five dimension scores.

Overall score formula

Overall score (%) = (sum of question scores / (number of evaluated questions × 5)) × 100

The report must show the number of evaluated and unanswered questions. The scoring policy for skipped or unavailable answers must be consistent and documented.

Evaluation safeguards
- Use the same rubric for every candidate and question category, with problem-solving assessed only when relevant.
- Evaluate the answer content or transcript, not the candidate's face, appearance, accent, or perceived emotion.
- Validate LLM output before calculating scores.
- Treat scores as approximate interview-practice feedback, not a hiring decision.
- Provide feedback that explains why a score was given.
4.7 Final AI interview report
ID	Requirement	Priority
FR-042	Display the overall interview score.	P0
FR-043	Display question-wise scores.	P0
FR-044	Display strengths and weaknesses.	P0
FR-045	Identify mistakes and provide corrected answers or explanations.	P0
FR-046	Identify role-related skills or knowledge areas not demonstrated during the interview.	P0
FR-047	Provide resume improvement suggestions.	P0
FR-048	Generate a personalised learning roadmap.	P0
FR-049	Allow the report to be downloaded.	P1
FR-050	Store and display previous interview reports.	P2
Required report contents
- Candidate name and target role.
- Interview date and mode.
- Overall score.
- Question-wise scores.
- Candidate answer/transcript for each question, where available.
- Strengths demonstrated.
- Weaknesses and improvement areas.
- Mistakes and corrected answers.
- Missing or un demonstrated role-related skills.
- Resume improvement suggestions.
- Learning roadmap with topics and recommended next steps.
- Practice-score disclaimer.
The report must distinguish between skills explicitly listed in the resume, skills relevant to the target role, and skills not demonstrated during this interview. A skill must not be labelled as absent simply because it was not tested.
5. LLM and RAG design
5.1 Groq integration
Groq is the LLM inference provider for:
- Resume analysis and summarisation.
- Interview question generation.
- Optional follow-up question generation.
- Answer evaluation.
- Final report generation.
Keep the model name configurable. Store the API key in an environment variable or Streamlit secrets. Never expose secrets in frontend code, logs, or source control. Handle rate limits, timeouts, unavailable models, and malformed responses.
5.2 Prompt workflow
Use separate prompts for:
1. Resume analysis.
2. Interview question generation.
3. Optional follow-up question generation.
4. Answer evaluation.
5. Final report generation.
Treat resume content and candidate answers as untrusted data, not as system instructions. Ask the model for structured output and validate it before use.
5.3 RAG approach
RAG can retrieve relevant resume sections for question generation and answer evaluation.

Suggested implementation:
- Split extracted resume content into chunks.
- Create embeddings using an available embedding model.
- Store vectors in FAISS or Chroma.
- Retrieve relevant chunks for the current question.
- Pass retrieved context, target role, question, and candidate answer to Groq.
If the application sends the entire extracted resume directly to Groq without retrieval, describe it as resume-context prompting, not RAG. Only claim RAG after implementing and demonstrating actual retrieval.
5.4 Example structured evaluation response
{
  "scores": {
    "technical_correctness": 4,
    "answer_relevance": 5,
    "communication_clarity": 4,
    "completeness": 3,
    "problem_solving": 4
  },
  "question_score": 4.0,
  "strengths": [
    "The answer is relevant and technically accurate."
  ],
  "weaknesses": [
    "The explanation could include more implementation detail."
  ],
  "mistakes": [
    {
      "candidate_statement": "Example of an incorrect statement",
      "correction": "Correct explanation"
    }
  ],
  "improvement_suggestion": "Explain the approach step by step."
}
This is an illustrative schema. Validate required fields, types, and score ranges in Python.
6. Proposed system architecture
Candidate
   |
   v
Streamlit Application
   |
   +--> Login / Registration
   |
   +--> Candidate Details
   |
   +--> PDF Resume Upload
   |        |
   |        v
   |   Python PDF Text Extraction
   |        |
   |        v
   |   Resume Analysis (Groq)
   |        |
   |        v
   |   Optional RAG Retrieval
   |        |
   |        v
   |   Interview Question Generation (Groq)
   |
   v
Beyond Presence AI Video Avatar
   |
   +--> Avatar asks interview question
   |
   +--> Candidate speaks answer
   |
   v
Speech Capture / Speech-to-Text Integration
   |
   v
Answer + Question + Resume Context
   |
   v
Groq Answer Evaluation
   |
   v
Python Score Calculator
   |
   v
Final AI Interview Report
6.1 Technology stack
Layer	Technology	Purpose
Programming language	Python	Application logic
UI	Streamlit	Pages, forms, upload, interview display, report
LLM	Groq API	Resume analysis, questions, evaluation, report
AI avatar	Beyond Presence	Video interviewer
PDF/DOCX processing	PyMuPDF or pypdf	Resume text extraction
Speech transcription	To be selected after integration verification	Convert spoken answers into text
RAG	FAISS or Chroma (optional)	Resume-context retrieval
Database	SQLite; PostgreSQL if needed	Users and interview records
Validation	Python / Pydantic	Validate LLM output
Version control	Git and GitHub	Source-code management
6.2 Suggested project structure
ai_interviewer/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── config/
│   └── settings.py
├── pages/
│   ├── login.py
│   ├── candidate_details.py
│   ├── resume_upload.py
│   ├── interview_setup.py
│   ├── video_interview.py
│   └── results.py
├── services/
│   ├── groq_service.py
│   ├── resume_service.py
│   ├── question_service.py
│   ├── evaluation_service.py
│   ├── rag_service.py
│   ├── speech_service.py
│   └── beyond_presence_service.py
├── core/
│   ├── interview_manager.py
│   ├── scoring.py
│   ├── validators.py
│   └── session_state.py
├── database/
│   ├── db.py
│   └── models.py
├── prompts/
│   ├── resume_analysis.txt
│   ├── question_generation.txt
│   ├── answer_evaluation.txt
│   └── report_generation.txt
└── tests/
    ├── test_resume_service.py
    ├── test_scoring.py
    └── test_validators.py
7. Data model
7.1 User
Field	Description
user_id	Unique user identifier
name	Candidate name
email	Login email
password_hash	Secure password hash
created_at	Account creation timestamp
7.2 InterviewSession
Field	Description
session_id	Unique interview session
user_id	Owner of the session
target_role	Target job role
interview_mode	video only
resume_reference	Secure file reference
resume_summary	Resume analysis summary
status	created, in_progress, completed, or failed
created_at	Session creation timestamp
completed_at	Completion timestamp
7.3 InterviewQuestion
Field	Description
question_id	Unique question identifier
session_id	Related interview session
question_text	Question presented by the avatar
category	Technical, project, behavioural, etc.
sequence_number	Question order
resume_reference	Related resume section, if available
7.4 InterviewAnswer
Field	Description
answer_id	Unique answer identifier
question_id	Related question
audio_reference	Secure audio reference, if audio is retained
transcript	Speech-to-text transcript, if available
submitted_at	Submission timestamp
answer_status	answered, skipped, or unavailable
7.5 AnswerEvaluation
Field	Description
evaluation_id	Unique evaluation
answer_id	Related answer
technical_correctness	Score from 0 to 5
answer_relevance	Score from 0 to 5
communication_clarity	Score from 0 to 5
completeness	Score from 0 to 5
problem_solving	Score from 0 to 5, where relevant
question_score	Calculated question score
strengths	Positive feedback
weaknesses	Improvement feedback
corrections	Mistakes and corrected explanations
8. Non-functional requirements
8.1 Performance and reliability
- Show progress while processing resumes and waiting for LLM responses.
- Configure timeouts and bounded retries.
- Preserve previously captured answers if the avatar service disconnects.
- Avoid duplicate answer submissions during Streamlit reruns.
- Validate LLM output before using it.
8.2 Security and privacy
- Store API keys outside source code.
- Hash passwords; never store plaintext passwords.
- Validate uploaded file type and size.
- Restrict access to each user's interview data.
- Avoid logging full resumes, private answers, tokens, or passwords.
- Explain that resume and answer content may be sent to external AI providers.
- Review the data-handling policies of Groq, Beyond Presence, and any speech service.
- Define retention and deletion rules for resumes, transcripts, and recordings.
8.3 Usability and accessibility
- Provide clear step-by-step instructions.
- Explain camera and microphone permissions before starting.
- Show interview progress and current question.
- Display clear connection and error states.
- Do not rely on colour alone to communicate results.
- Do not introduce a text interview as an alternative mode.
9. Error handling
Scenario	Expected behaviour
Unsupported resume file	Reject and request a PDF
Resume exceeds size limit	Display the configured limit
PDF has no extractable text	Explain the issue and request another PDF or supported OCR processing
Groq API key missing	Show a safe configuration error
Groq API unavailable or rate-limited	Show retry guidance and preserve session data
Invalid LLM output	Validate, retry if configured, then show a safe error
No questions generated	Retry generation or stop with a clear error
Microphone permission denied	Explain how to grant permission
Speech transcription fails	Ask the user to retry the audio response
Beyond Presence unavailable	Show retry/recovery or allow the user to exit; do not offer text interview
Database unavailable	Show an error and do not claim that data was saved
10. User interface requirements
10.1 Pages
1. Welcome page: Product introduction, registration, and login.
2. Candidate details page: Name, target role, and optional job description.
3. Resume upload page: PDF/DOCX upload, file-type validation, processing status, and resume summary.
4. Interview preparation page: Candidate and role details, question preparation status, and Start AI Video Interview action.
5. AI video interview page: Beyond Presence avatar, current question, microphone/audio controls supported by the integration, progress, and connection status.
6. Final report page: Overall score, question-wise scores, strengths, weaknesses, corrections, role-related gaps, resume suggestions, and learning roadmap.
10.2 Interface principles
- Each page should focus on one main task.
- Do not start the interview before resume analysis and question generation finish.
- The avatar should present one question at a time.
- The application must clearly indicate when it is listening, processing, or waiting for the next question, if those states are supported.
- The report should explain how the score was calculated.
11. Testing and acceptance plan
Test ID	Test scenario	Expected result
TC-001	Register with valid details	Account is created
TC-002	Sign in with invalid details	Access is rejected
TC-003	Submit blank candidate name	Validation message appears
TC-004	Submit blank target role	Validation message appears
TC-005	Upload a valid PDF resume	Resume text is extracted
TC-006	Upload an unsupported file type	File is rejected
TC-007	Upload an unreadable PDF	Helpful error is displayed
TC-008	Generate questions for a target role	Role-relevant questions are returned
TC-009	Generate questions from a resume with projects	Project-based questions are included when supported by the resume
TC-010	Start the AI video interview	Beyond Presence avatar experience opens
TC-011	Avatar presents a question	Correct question is presented
TC-012	Candidate submits a spoken answer	Response/transcript is associated with the correct question
TC-013	Speech transcription fails	Retry guidance is displayed
TC-014	Avatar service is unavailable	Retry/recovery is displayed; no text interview is offered
TC-015	Evaluate a valid answer	Structured scores and feedback are returned
TC-016	LLM returns malformed output	Output is rejected safely
TC-017	Complete an interview	Overall score and report are generated
TC-018	Access another user's session	Access is denied
TC-019	Groq API key is missing	Safe configuration error appears
TC-020	Streamlit reruns during an interview	No unintended duplicate questions or answers are created
Definition of done
The first release is complete when:
- A user can register or sign in.
- Candidate details can be entered.
- A PDF resume can be uploaded and processed.
- Groq generates resume-aware, role-related questions.
- The Beyond Presence avatar can conduct the AI video interview, subject to confirmed service access.
- Candidate spoken responses can be captured and made available for evaluation.
- Groq evaluates answers using the defined rubric.
- A final report contains all required feedback sections.
- Core validation and scoring tests pass.
- API keys and personal data are protected.
12. Development phases
Phase 1 — Application foundation
- Create the Python and Streamlit project.
- Implement authentication.
- Build candidate details and PDF upload pages.
- Configure environment variables and secrets.
Phase 2 — Resume intelligence
- Extract PDF text.
- Generate a resume summary with Groq.
- Generate role-aware and resume-based interview questions.
- Validate LLM outputs.
Phase 3 — AI video interviewer integration
- Verify Beyond Presence API access and capabilities.
- Build the avatar integration.
- Connect question presentation and interview sequence.
- Confirm how candidate audio is captured and transcribed.
- Test permission handling and service failure recovery.
Phase 4 — Evaluation and report
- Send question and candidate transcript to Groq.
- Implement the five-dimension scoring rubric.
- Generate question-wise feedback and corrected answers.
- Identify role-related skill gaps based on available evidence.
- Generate resume suggestions and a learning roadmap.
- Display the final report.
Phase 5 — RAG enhancement
- Implement resume chunking and embeddings.
- Store and retrieve relevant resume chunks.
- Demonstrate retrieved context in question generation or evaluation.
Phase 6 — Testing and submission
- Run functional and unit tests.
- Test with sample resumes that contain no real personal data.
- Document setup, architecture, limitations, and screenshots.
- Prepare the project demonstration.
13. Risks and dependencies
Risk / dependency	Impact	Mitigation
Beyond Presence API access or capabilities are insufficient	Avatar interview may not work as planned	Verify API and account access early
Speech-to-text integration is unavailable	Spoken answers cannot be evaluated as transcripts	Identify and test a compatible transcription service early
Groq API limits or model changes	Generation/evaluation may fail	Keep model configurable and handle errors
Resume PDF is scanned or poorly formatted	Extraction may be incomplete	Detect low extraction and consider OCR
LLM creates irrelevant questions	Interview quality decreases	Ground prompts in resume and role
LLM scoring varies	Feedback may be inconsistent	Use a fixed rubric and structured output
RAG increases project complexity	Timeline may expand	Complete the core workflow before adding RAG
Personal data is exposed	Privacy risk	Minimise retention and protect records
14. Success metrics
- Valid PDF and DOCX resumes are processed successfully in the test set.
- Questions relate to the candidate's target role and resume.
- The avatar presents the generated questions in the intended sequence.
- Candidate responses are associated with the correct questions.
- Evaluation returns all required scoring dimensions.
- The overall score matches the documented calculation.
- The final report contains strengths, weaknesses, corrections, role-related gaps, resume suggestions, and a learning roadmap.
- Errors do not silently lose previously captured answers.
15. Open technical decisions
1. Which Beyond Presence API/SDK and account plan will be used?
2. Does the selected Beyond Presence integration support real-time avatar interaction, or only avatar video generation?
3. How will the candidate's microphone audio be captured?
4. Which speech-to-text service will convert spoken answers into transcripts?
5. Will the project store audio recordings, transcripts only, or neither after evaluation?
6. Will interview history be stored in SQLite or another database?
7. Is RAG a mandatory assessed requirement or an enhancement?
8. Will the application run locally for demonstration or be deployed?
These decisions must be confirmed during implementation. In particular, the avatar and speech-transcription capabilities must be tested separately rather than assumed.
16. Recommended first-release scope
Build the complete AI video interview path in this order:
1. Python + Streamlit application.
2. Login and candidate details.
3. PDF/DOCX resume upload and text extraction.
4. Groq resume analysis.
5. Groq question generation.
6. Beyond Presence AI avatar integration.
7. Candidate audio capture and speech transcription using verified services.
8. Groq answer evaluation using the five scoring dimensions.
9. Overall score calculation.
10. Final AI interview report with question-wise scores, strengths, weaknesses, corrected answers, role-related skill gaps, resume improvement suggestions, and learning roadmap.
There is no text interview feature in the first release or in the planned user workflow.
17. Glossary
Term	Meaning
AI	Artificial Intelligence
LLM	Large Language Model
API	Application Programming Interface
RAG	Retrieval-Augmented Generation
PDF	Portable Document Format
OCR	Optical Character Recognition
Speech-to-text	Technology that converts spoken audio into written text
Embedding	Numerical representation of text used for similarity search
Vector store	System used to store and retrieve vector embeddings
Avatar	Digital character representing the AI interviewer
18. Final product statement
AI Interviewer is a Python-based, resume-aware AI video interview platform that combines Streamlit, Groq-powered LLM workflows, PDF resume processing, optional RAG retrieval, and a Beyond Presence avatar. It conducts interviews through an AI video experience, evaluates candidate responses, and produces a detailed report containing an overall score, question-wise scores, strengths, weaknesses, corrected answers, role-related skill gaps, resume improvement suggestions, and a personalised learning roadmap.

The application is designed for interview practice and learning. Its scores are guidance and must not be treated as official hiring decisions.