from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st


_ICON_GLYPHS = {
    "sparkles": "✦",
    "file": "▤",
    "target": "◎",
    "video": "▣",
    "brain": "✣",
    "chart": "▥",
    "route": "↗",
    "user": "●",
    "briefcase": "▰",
    "upload": "↑",
    "mic": "♩",
    "check": "✓",
    "arrow": "↗",
    "lock": "▣",
    "book": "▤",
    "layers": "▱",
    "volume": "◖",
    "camera": "▣",
    "phone": "⌕",
    "clock": "◷",
    "play": "▶",
    "info": "i",
    "shield": "⬟",
}


def _icon(name: str, css_class: str = "icon") -> str:
    return (
        f'<span class="{css_class} glyph-icon glyph-{name}" aria-hidden="true">'
        f'{_ICON_GLYPHS[name]}</span>'
    )


def _avatar_illustration(css_class: str) -> str:
    return f"""
    <div class="portrait {css_class}" role="img" aria-label="Illustrated AI interviewer preview">
      <div class="portrait-window window-one"></div>
      <div class="portrait-window window-two"></div>
      <div class="portrait-person">
        <div class="portrait-body">
          <div class="portrait-shirt"></div>
          <div class="portrait-tie"></div>
          <div class="portrait-lapel lapel-left"></div>
          <div class="portrait-lapel lapel-right"></div>
        </div>
        <div class="portrait-neck"></div>
        <div class="portrait-face">
          <div class="portrait-hair"></div>
          <span class="portrait-brow brow-left"></span>
          <span class="portrait-brow brow-right"></span>
          <span class="portrait-eye eye-left"></span>
          <span class="portrait-eye eye-right"></span>
          <span class="portrait-nose"></span>
          <span class="portrait-smile"></span>
        </div>
      </div>
    </div>
    """


def _feature_card(icon: str, title: str, description: str, index: int) -> str:
    return (
        f'<article class="feature-card rise" style="--delay:{index * 70}ms">'
        f'{_icon(icon, "feature-icon")}<h3>{escape(title)}</h3>'
        f'<p>{escape(description)}</p></article>'
    )


def _step_card(number: str, icon: str, title: str, description: str) -> str:
    return (
        f'<article class="step-card"><div class="step-icon">{_icon(icon)}</div>'
        f'<span class="step-number">STEP {number}</span>'
        f'<h3>{escape(title)}</h3><p>{escape(description)}</p></article>'
    )


def _stat_card(icon: str, title: str, caption: str) -> str:
    return (
        f'<article class="stat-card">{_icon(icon, "stat-icon")}'
        f'<div><h3>{escape(title)}</h3><p>{escape(caption)}</p></div></article>'
    )


def _evaluation_card(title: str, width: str, score: str) -> str:
    return (
        f'<div class="evaluation-row"><div class="evaluation-label">'
        f'<span>{escape(title)}</span><b>{escape(score)}</b></div>'
        f'<div class="meter"><i style="width:{width}"></i></div></div>'
    )


def _report_item(icon: str, title: str, body: str) -> str:
    return (
        f'<div class="report-item">{_icon(icon, "report-icon")}'
        f'<div><b>{escape(title)}</b><span>{escape(body)}</span></div></div>'
    )


def build_landing_html(theme: str = "dark") -> str:
    if theme not in {"dark", "light"}:
        raise ValueError("theme must be 'dark' or 'light'")

    login_url = f"/login?theme={theme}"
    demo_url = f"/?demo=true&theme={theme}"
    home_url = f"/?theme={theme}"

    features = [
        ("file", "AI Resume Analysis", "Upload a PDF or DOCX resume. The AI highlights your listed skills, education, projects, and experience."),
        ("target", "Personalised Questions", "Practise with questions tailored to your resume and the job role you choose."),
        ("video", "Human-Like AI Interviewer", "Meet an AI avatar for a realistic, voice-led video interview experience."),
        ("brain", "Intelligent Answer Evaluation", "Groq evaluates correctness, relevance, clarity, completeness, and problem-solving."),
        ("chart", "Detailed Performance Report", "Review your overall and question-wise scores, strengths, weaknesses, and corrections."),
        ("route", "Personalised Learning Roadmap", "See improvement areas and practical next steps for building role-related skills."),
    ]
    feature_markup = "".join(
        _feature_card(icon, title, description, index)
        for index, (icon, title, description) in enumerate(features)
    )

    stats = [
        ("target", "Resume-based questions", "Built around your experience"),
        ("video", "AI video interview", "Practise by speaking naturally"),
        ("brain", "Smart answer evaluation", "One consistent practice rubric"),
        ("route", "Learning roadmap", "Clear next steps to improve"),
    ]
    stat_markup = "".join(
        _stat_card(icon, title, caption) for icon, title, caption in stats
    )

    steps = [
        ("01", "user", "Create your account", "Register and enter your name to begin."),
        ("02", "briefcase", "Choose your dream role", "Tell us which job role you are preparing for."),
        ("03", "upload", "Upload your resume", "Add your resume as a PDF or DOCX file."),
        ("04", "sparkles", "Let AI understand your profile", "Groq analyses your resume and prepares relevant questions."),
        ("05", "video", "Start your video interview", "Meet your AI interviewer and answer through your voice."),
        ("06", "chart", "Get your performance report", "Review your feedback, corrections, and learning roadmap."),
    ]
    step_markup = "".join(
        _step_card(number, icon, title, description)
        for number, icon, title, description in steps
    )

    evaluation = [
        ("Technical correctness", "78%", "3.9 / 5"),
        ("Answer relevance", "88%", "4.4 / 5"),
        ("Communication clarity", "82%", "4.1 / 5"),
        ("Completeness", "70%", "3.5 / 5"),
        ("Problem-solving ability", "76%", "3.8 / 5"),
    ]
    evaluation_markup = "".join(
        _evaluation_card(title, width, score)
        for title, width, score in evaluation
    )

    report_items = [
        ("check", "Strengths", "Clear explanations and relevant examples"),
        ("layers", "Areas to improve", "Add more implementation detail"),
        ("book", "Mistakes and Corrected Answers", "Review example explanations"),
        ("target", "Role-related skills", "Topics to practise next"),
        ("file", "Resume suggestions", "Make project impact easier to scan"),
        ("route", "Learning roadmap", "Recommended topics and next steps"),
    ]
    report_markup = "".join(
        _report_item(icon, title, body)
        for icon, title, body in report_items
    )

    return f"""
    <div class="ai-landing" data-theme="{theme}">
      <header class="site-nav">
        <a class="brand" href="{home_url}" aria-label="AI Interviewer home">
          <span class="brand-mark">{_icon("sparkles", "brand-spark")}</span>
          <span>ai<span class="brand-accent">interviewer</span></span>
        </a>
        <nav class="nav-links" aria-label="Main navigation">
          <a href="#home">Home</a><a href="#features">Features</a>
          <a href="#how-it-works">How It Works</a><a href="#about">About</a>
          <a href="{demo_url}">Try Demo</a>
        </nav>
        <div class="nav-actions">
          <a class="nav-login" href="{login_url}">Login</a>
          <a class="button button-small button-primary" href="{login_url}">Get Started {_icon("arrow", "button-arrow")}</a>
        </div>
      </header>

      <main>
        <section class="hero-section section-wrap" id="home">
          <div class="hero-copy">
            <div class="eyebrow"><span class="eyebrow-dot"></span> YOUR PERSONAL AI INTERVIEW COACH</div>
            <h1>Your Next Interview.<br><span>Powered by AI.</span></h1>
            <p class="hero-tagline">Practice smarter. Speak confidently. Get hired faster.</p>
            <p class="hero-description">Experience realistic AI-powered video interviews tailored to your resume and dream job role. Get instant feedback, discover your strengths, and improve your interview performance.</p>
            <div class="hero-actions">
              <a class="button button-primary" href="{login_url}">Start Your Interview {_icon("arrow", "button-arrow")}</a>
              <a class="button button-ghost" href="{demo_url}">{_icon("play", "button-play")} Try Demo</a>
              <a class="button button-ghost" href="#features">{_icon("play", "button-play")} Explore Features</a>
            </div>
            <div class="hero-proof">
              <span>{_icon("lock", "proof-icon")} Your practice, your pace</span>
              <span class="proof-divider"></span>
              <span>{_icon("video", "proof-icon")} Video interviews only</span>
            </div>
          </div>

          <div class="hero-visual">
            <div class="float-label label-active"><i></i> AI interviewer active</div>
            <div class="float-label label-resume">{_icon("file", "tiny-icon")} Resume-based questions</div>
            <div class="float-label label-evaluation">{_icon("sparkles", "tiny-icon")} Smart evaluation</div>
            <div class="call-preview hero-call">
              <div class="call-topbar">
                <span class="window-dots"><i></i><i></i><i></i></span>
                <span class="call-title">AI VIDEO INTERVIEW <b>PREVIEW</b></span>
                <span class="call-lock">{_icon("lock", "tiny-icon")}</span>
              </div>
              <div class="avatar-art" role="img" aria-label="Illustrated AI interviewer preview">
                <div class="avatar-orb"></div>
                {_avatar_illustration("portrait-large")}
                <div class="preview-live"><i></i> VISUAL PREVIEW · NOT LIVE</div>
                <div class="preview-caption"><b>Alex</b><span>AI interviewer concept</span></div>
                <div class="audio-wave" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
              </div>
              <div class="call-controls">
                <span>{_icon("mic", "control-icon")}<small>Microphone</small></span>
                <span>{_icon("camera", "control-icon")}<small>Camera</small></span>
                <span class="control-status"><i></i> Preview only</span>
              </div>
            </div>
            <div class="float-label label-interaction">{_icon("volume", "tiny-icon")} Real-time interaction</div>
          </div>
        </section>

        <section class="stats-section section-wrap" aria-label="Platform capabilities">
          <div class="section-kicker">A smarter way to practise</div>
          <div class="stats-grid">{stat_markup}</div>
        </section>

        <section class="content-section section-wrap" id="features">
          <div class="section-heading">
            <div class="eyebrow">YOUR PRACTICE TOOLKIT</div>
            <h2>Everything You Need to<br><span>Ace Your Interview</span></h2>
            <p>One focused experience, from resume insights to a plan for what to learn next.</p>
          </div>
          <div class="features-grid">{feature_markup}</div>
        </section>

        <section class="how-section section-wrap" id="how-it-works">
          <div class="section-heading">
            <div class="eyebrow">A CLEAR PATH FORWARD</div>
            <h2>From “I hope I’m ready”<br><span>to “Let’s do this.”</span></h2>
            <p>Six straightforward steps. One realistic video practice interview.</p>
          </div>
          <div class="steps-grid">{step_markup}</div>
        </section>

        <section class="experience-section section-wrap" id="experience">
          <div class="experience-copy">
            <div class="eyebrow">SPEAK IT OUT. BUILD CONFIDENCE.</div>
            <h2>Practise the moment,<br><span>not just the answer.</span></h2>
            <p>Meet a human-like AI interviewer in a video-call experience. Hear one question at a time, answer out loud, and focus on communicating your ideas.</p>
            <ul class="check-list">
              <li>{_icon("check", "check-icon")} Avatar-led questions in sequence</li>
              <li>{_icon("check", "check-icon")} Spoken responses, transcribed for feedback</li>
              <li>{_icon("check", "check-icon")} Resume-aware interview practice</li>
            </ul>
            <a class="text-link" href="{login_url}">Get ready for your first practice {_icon("arrow", "button-arrow")}</a>
          </div>
          <div class="experience-mock">
            <div class="mock-banner">{_icon("sparkles", "tiny-icon")} VISUAL PREVIEW ONLY · NOT CONNECTED <span class="mock-live-status"><i></i> LIVE INTERVIEW</span></div>
            <div class="mock-stage">
              <div class="mock-avatar">
                {_avatar_illustration("portrait-small")}
                <span class="mock-name">Alex <small>AI INTERVIEWER</small></span>
              </div>
              <div class="mock-question">
                <span class="question-label"><i></i> SAMPLE QUESTION</span>
                <p>“Tell me about yourself.”</p>
                <span class="question-hint">Example shown for design preview only</span>
              </div>
            </div>
            <div class="mock-controls">
              <button class="mock-control" disabled>{_icon("mic", "control-icon")}<span>Mic</span></button>
              <button class="mock-control" disabled>{_icon("camera", "control-icon")}<span>Camera</span></button>
              <button class="mock-end" disabled>{_icon("phone", "control-icon")} End Interview</button>
            </div>
          </div>
        </section>

        <section class="evaluation-section section-wrap" id="evaluation">
          <div class="evaluation-copy">
            <div class="eyebrow">FAIRER, CLEARER PRACTICE FEEDBACK</div>
            <h2>Understand Your<br><span>Interview Performance</span></h2>
            <p>Groq evaluates the content of your spoken answers using the same five-dimension practice rubric and turns the results into actionable feedback.</p>
            <div class="illustrative-note">{_icon("info", "tiny-icon")} Illustrative example only · Not a real candidate score</div>
          </div>
          <div class="evaluation-panel">
            <div class="panel-top"><span>Answer evaluation</span><span class="sample-chip">SAMPLE</span></div>
            {evaluation_markup}
            <div class="panel-foot">{_icon("shield", "tiny-icon")} Practice guidance, not a hiring decision</div>
          </div>
        </section>

        <section class="report-section section-wrap">
          <div class="section-heading">
            <div class="eyebrow">FEEDBACK YOU CAN USE</div>
            <h2>A report that turns practice<br><span>into a plan.</span></h2>
            <p>See what came through clearly—and what you can strengthen before the real thing.</p>
          </div>
          <div class="report-dashboard">
            <div class="dashboard-head">
              <div><span class="dashboard-label">PRACTICE REPORT PREVIEW</span><h3>Interview performance</h3></div>
              <span class="sample-chip">ILLUSTRATIVE ONLY</span>
            </div>
            <div class="dashboard-content">
              <div class="score-card">
                <span class="score-title">Overall interview score</span>
                <div class="score-ring"><div><b>82</b><small>/ 100</small></div></div>
                <span class="score-disclaimer">Illustrative sample</span>
                <div class="mini-chart"><i style="height:34%"></i><i style="height:52%"></i><i style="height:44%"></i><i style="height:68%"></i><i style="height:59%"></i><i style="height:82%"></i><i style="height:73%"></i></div>
                <div class="chart-caption">Question-wise sample scores</div>
              </div>
              <div class="report-grid">{report_markup}</div>
            </div>
            <div class="dashboard-foot">{_icon("lock", "tiny-icon")} Example layout only. Your report is generated after your practice interview.</div>
          </div>
        </section>

        <section class="about-section section-wrap" id="about">
          <div class="about-mark">{_icon("sparkles", "about-icon")}</div>
          <div>
            <div class="eyebrow">BUILT FOR LEARNING</div>
            <h2>Practice that feels personal.</h2>
            <p>AI Interviewer is a final-year project designed to help students and job seekers rehearse interviews through a resume-aware AI video experience. It provides learning feedback—not hiring decisions or guarantees.</p>
            <div class="tech-chips"><span>Python</span><span>Streamlit</span><span>Groq</span><span>Beyond Presence</span><span>RAG</span></div>
          </div>
        </section>

        <section class="cta-section section-wrap">
          <div class="cta-glow"></div>
          <div class="cta-content">
            <div class="eyebrow">YOUR NEXT STEP STARTS HERE</div>
            <h2>Your Dream Job Starts With<br>a Practice Interview.</h2>
            <p>Prepare with confidence. Practise with AI. Improve with every answer.</p>
            <a class="button button-primary button-cta" href="{login_url}">Start Your Free Interview {_icon("arrow", "button-arrow")}</a>
            <span class="cta-caption">{_icon("video", "tiny-icon")} Video interview practice only</span>
          </div>
        </section>
      </main>

      <footer class="site-footer">
        <div class="footer-main">
          <div class="footer-brand">
            <a class="brand" href="{home_url}"><span class="brand-mark">{_icon("sparkles", "brand-spark")}</span><span>ai<span class="brand-accent">interviewer</span></span></a>
            <p>Your personal AI interview coach. Practise by video, get thoughtful feedback, and find your next step.</p>
          </div>
          <div class="footer-links"><b>Explore</b><a href="#home">Home</a><a href="#features">Features</a><a href="#how-it-works">How it works</a><a href="#about">About</a></div>
          <div class="footer-links"><b>Get started</b><a href="{login_url}">Login</a><a href="{login_url}">Create account</a><a href="#experience">Video experience</a></div>
          <div class="footer-tech"><b>Made with</b><div class="tech-chips"><span>Python</span><span>Groq</span><span>Beyond Presence</span><span>RAG</span><span>Streamlit</span></div></div>
        </div>
        <div class="footer-bottom"><span>© 2026 AI Interviewer · Final-year project</span><span>Practice feedback is guidance, not an employment decision.</span></div>
      </footer>
    </div>
    """


def render_landing_page(theme: str = "dark") -> None:
    css_path = Path(__file__).resolve().parent.parent / "assets" / "landing.css"
    css = css_path.read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>{build_landing_html(theme)}")
