from __future__ import annotations

import streamlit as st


_THEME_CONTROL_CSS = """
<style>
.st-key-app-theme-control {
  position: relative !important;
  width: 100% !important;
  margin: 0 !important;
  padding: 6px max(18px, calc((100vw - 1180px) / 2)) 4px;
  align-items: flex-end;
}
.st-key-app-theme-control [data-testid="stToggle"] {
  min-height: 28px;
  margin: 0;
  padding: 4px 10px;
  border: 1px solid var(--theme-control-border);
  border-radius: 11px;
  background: var(--theme-control-background);
  box-shadow: 0 5px 16px rgba(0, 0, 0, .1);
  backdrop-filter: blur(14px);
}
.st-key-app-theme-control [data-testid="stWidgetLabel"] p {
  margin-bottom: 0;
  color: var(--theme-control-text);
  font-size: 12px;
  font-weight: 600;
}
.stApp {
  background: var(--app-background) !important;
  color: var(--app-foreground);
  color-scheme: var(--app-color-scheme);
}
.stApp [data-testid="stHeader"] {
  background: transparent;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p,
.stApp label, .stApp [data-testid="stMarkdownContainer"] {
  color: var(--app-foreground);
}
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {
  border-color: var(--app-border);
  background-color: var(--app-surface);
  color: var(--app-foreground);
}
.stApp [data-testid="stFileUploader"] section,
.stApp [data-testid="stExpander"],
.stApp [data-testid="stMetric"],
.stApp [data-testid="stForm"] {
  border-color: var(--app-border);
  background-color: var(--app-surface);
  color: var(--app-foreground);
}
.stApp [data-testid="stTabs"] button {
  color: var(--app-foreground);
}
</style>
"""

_DARK_THEME_CSS = """
<style>
:root { color-scheme: dark; }
.stApp {
  --app-background: #080b18;
  --app-foreground: #f5f6ff;
  --app-surface: #11172a;
  --app-border: rgba(179, 190, 255, .18);
  --app-color-scheme: dark;
  --theme-control-background: rgba(16, 20, 40, .9);
  --theme-control-border: rgba(179, 190, 255, .24);
  --theme-control-text: #f5f6ff;
}
</style>
"""

_LIGHT_THEME_CSS = """
<style>
:root { color-scheme: light; }
.stApp {
  --app-background: #f5f7fc;
  --app-foreground: #20243a;
  --app-surface: #ffffff;
  --app-border: rgba(43, 53, 87, .18);
  --app-color-scheme: light;
  --theme-control-background: rgba(255, 255, 255, .94);
  --theme-control-border: rgba(72, 81, 119, .2);
  --theme-control-text: #20243a;
  background-image: none !important;
}
.stApp [data-testid="stFileUploader"] section,
.stApp [data-testid="stExpander"],
.stApp [data-testid="stMetric"],
.stApp [data-testid="stForm"] {
  box-shadow: 0 5px 20px rgba(34, 45, 80, .05);
}
.stApp [data-testid="stAlert"] {
  background-color: #ffffff;
  color: #20243a;
}
</style>
"""


def _persist_theme_choice() -> None:
    theme = "light" if st.session_state.app_light_theme else "dark"
    st.query_params["theme"] = theme


def render_theme_control() -> str:
    if "app_light_theme" not in st.session_state:
        st.session_state.app_light_theme = st.query_params.get("theme") == "light"

    with st.container(key="app-theme-control"):
        st.toggle(
            "Light theme",
            key="app_light_theme",
            help="Switch between light and dark appearance.",
            on_change=_persist_theme_choice,
        )

    theme = "light" if st.session_state.app_light_theme else "dark"
    theme_css = _LIGHT_THEME_CSS if theme == "light" else _DARK_THEME_CSS
    st.markdown(_THEME_CONTROL_CSS + theme_css, unsafe_allow_html=True)
    return theme
