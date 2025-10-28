import streamlit as st
import sys, traceback

try:
    st.set_page_config(page_title="Project Samarth", layout="wide")
    st.title("Project Samarth")
except Exception as e:
    st.error(f"App failed to start: {e}")
    st.code(traceback.format_exc())


import time
import streamlit as st

# Import your chatbot runner (uses your existing chatbot.py)
try:
    from chatbot import (
        run_conversation_groq,
    )  # <- keep this as-is (your file is chatbot.py)
except ImportError:
    st.error("Error: Could not import run_conversation_groq from chatbot.py.")
    st.stop()

# ---------- Page setup ----------
st.set_page_config(
    page_title="Project Samarth Q&A",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Global styles ----------
st.markdown(
    """
<style>
/* ---------- Root background & scrollbars ---------- */
:root {
  --bg: #0b1220;
  --card: #101a2b;
  --muted: #93a3b0;
  --primary: #7c3aed;
  --primary-weak: #c4b5fd;
  --success: #10b981;
  --success-weak: #d1fae5;
  --danger: #ef4444;
}

/* Background gradients */
html, body, [data-testid="stAppViewContainer"] {
  background: radial-gradient(1200px 600px at 20% -10%, rgba(124, 58, 237, 0.20), transparent 60%),
              radial-gradient(800px 400px at 90% 10%, rgba(34, 197, 94, 0.14), transparent 60%),
              var(--bg) !important;
  padding-top: 8px !important; /* extra breathing room so header never clips */
}

/* Smooth cards for all containers */
.block-container {
  padding-top: 2.6rem !important; /* increased from 1.2rem to pull content down */
}

/* ---------- Typography ---------- */
.app-title { 
  font-size: 2.1rem; 
  font-weight: 900; 
  letter-spacing: .2px;
  color: #f8fafc;
  margin-bottom: .2rem;
}
.app-subtitle {
  color: var(--muted);
  margin-bottom: .8rem;
  font-weight: 500;
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block; 
  padding: 5px 12px; 
  border-radius: 999px; 
  font-size: 0.82rem; 
  font-weight: 700; 
  margin-right: 8px;
  margin-bottom: 8px;
  color: #e9e5ff; 
  background: linear-gradient(135deg, rgba(124,58,237,.18), rgba(99,102,241,.18));
  border: 1px solid rgba(180, 156, 255, .35);
  backdrop-filter: blur(6px);
}

/* ---------- Metric cards ---------- */
[data-testid="stMetric"] {
  background: rgba(16, 26, 43, .65);
  border: 1px solid rgba(148,163,184,.25);
  border-radius: 16px;
  padding: 10px 12px;
  box-shadow: 0 8px 18px rgba(0,0,0,.22);
}

/* ---------- Chat bubbles ---------- */
.chat-bubble-user, .chat-bubble-bot {
  border-radius: 16px;
  padding: 14px 16px;
  margin: 6px 0 10px;
  border: 1px solid rgba(148,163,184,.20);
  box-shadow: 0 6px 14px rgba(0,0,0,.22);
}
.chat-bubble-user {
  background: linear-gradient(135deg, rgba(124,58,237,.35), rgba(59,130,246,.25));
  color: #f1f5f9;
}
.chat-bubble-bot {
  background: rgba(16, 26, 43, .72);
  color: #e5e7eb;
}

/* Answer highlight */
.answer-block {
  background: linear-gradient(135deg, rgba(16,185,129,.20), rgba(45,212,191,.15));
  border: 1px solid rgba(45,212,191,.45);
  padding: 14px 16px;
  border-radius: 14px;
  color: #eafff7;
  font-weight: 700;
  box-shadow: 0 10px 20px rgba(0,0,0,.25);
}

/* ---------- Expanders / code ---------- */
.streamlit-expanderHeader {
  font-weight: 700 !important;
  color: #e5e7eb !important;
}
.streamlit-expanderContent {
  background: rgba(16,26,43,.6);
  border-radius: 12px;
  border: 1px solid rgba(148,163,184,.20);
  padding: 10px 12px;
}
code, pre {
  color: #e5e7eb !important;
  background: rgba(17, 24, 39, .75) !important;
  border: 1px solid rgba(148,163,184,.25) !important;
  border-radius: 10px !important;
}

/* ---------- Buttons ---------- */
button[kind="secondary"] {
  border-radius: 12px !important;
}
.stButton > button {
  background: linear-gradient(135deg, #7c3aed, #6366f1) !important;
  color: white !important;
  border: none !important;
  border-radius: 12px !important;
  font-weight: 700 !important;
  box-shadow: 0 8px 20px rgba(124,58,237,.35) !important;
}
.stButton > button:hover {
  filter: brightness(1.04);
}

/* ---------- Input (chat) ---------- */
[data-testid="stChatInput"] > div {
  background: rgba(16, 26, 43, .75);
  border: 1px solid rgba(148,163,184,.30);
  border-radius: 16px;
  box-shadow: 0 8px 18px rgba(0,0,0,.25);
}
[data-testid="stChatInputTextArea"] textarea {
  color: #f3f4f6 !important;
}

/* Footer note */
.footer-note { font-size: 0.9rem; color: #93a3b0; }

/* Subtle link color */
a, .markdown-text-container a { color: #a78bfa; }
a:hover { color: #c4b5fd; }

/* ---------- Header container (fixed spacing & non-sticky) ---------- */
.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(90deg, rgba(28,25,60,0.9), rgba(17,24,39,0.9));
  border: 1px solid rgba(148,163,184,0.25);
  border-radius: 14px;
  padding: 1.2rem 1.6rem;
  margin: 1.2rem 0 1rem 0; /* top margin pulls it away from the top edge */
  box-shadow: 0 6px 16px rgba(0,0,0,0.3);
  position: relative;  /* ensure not sticky */
  top: auto;
  z-index: 1;
}
.header-left { flex: 1; }
.header-right { min-width: 230px; text-align: right; }
.header-card {
  background: rgba(16,26,43,0.75);
  border: 1px solid rgba(148,163,184,0.25);
  border-radius: 14px;
  padding: 10px 14px;
  display: inline-block;
  text-align: left;
  box-shadow: 0 4px 10px rgba(0,0,0,0.3);
}
.header-card b { color: #a78bfa; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Header ----------
# (extra spacer div – belt & suspenders to avoid any clipping in some browsers)
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

st.markdown(
    """
<div class="header-container">
  <div class="header-left">
    <div class="app-title">🌾 Project Samarth — Agriculture × Climate Q&A</div>
    <div class="app-subtitle">Ask natural questions over IMD rainfall (1901–2015) & MoA crop output (2009–2015).</div>
    <div>
      <span class="badge">Rainfall</span>
      <span class="badge">Top crops</span>
      <span class="badge">Totals</span>
      <span class="badge">Correlation</span>
    </div>
  </div>
  <div class="header-right">
    <div class="header-card">
      <div style="font-weight:700; color:#f3f4f6;">📍 State-level</div>
      <div style="line-height:1.4; font-size:0.9rem; color:#d1d5db; margin-top:4px;">
        <b>Rainfall Data:</b> 1901–2015<br>
        <b>Crop Data:</b> 2009–2015
      </div>
    </div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
with st.sidebar:
    st.header("🔎 About")
    st.write(
        "This prototype answers policy-style questions by combining rainfall and crop production data. It runs locally against a SQLite DB built from official CSVs."
    )
    st.write(
        "**Citations** are printed under each block so reviewers can trace data sources."
    )
    st.write("---")

    st.subheader("⚡ Quick Examples")
    examples = [
        "Compare rainfall of Kerala and Tamil Nadu in 2008 and show top 3 crops in those states for the same year",
        "Which state had more total crop production in 2014 — Tamil Nadu or Gujarat",
        "Analyze the relationship between rainfall and total crop production in Maharashtra over the last 10 years",
        "What is the correlation between rainfall and total crop output in Karnataka for the past 7 years?",
        "Which were the top 3 crops in Kerala in 2010",
    ]
    for i, ex in enumerate(examples, 1):
        if st.button(f"➡️ {ex}", use_container_width=True, key=f"ex_{i}"):
            st.session_state._prefill = ex
            st.session_state._submit_trigger = True

    st.write("---")
    st.subheader("🧾 Transcript")
    if "messages" in st.session_state and st.session_state.messages:
        txt = []
        for m in st.session_state.messages:
            role = m["role"].upper()
            txt.append(f"{role}: {m['content']}")
        st.download_button(
            "Download .txt", "\n\n".join(txt), "samarth_chat.txt", "text/plain"
        )

# ---------- Init session ----------
if "messages" not in st.session_state:
    st.session_state.messages = []  # [{role: 'user'|'assistant', content: str}]

# ---------- Render chat history ----------
for m in st.session_state.messages:
    if m["role"] == "user":
        st.markdown(
            f'<div class="chat-bubble-user">{m["content"]}</div>',
            unsafe_allow_html=True,
        )
    else:
        content = m["content"]
        if "\n\nAnswer:\n" in content:
            tools, answer = content.split("\n\nAnswer:\n", 1)
            with st.expander("📦 Tool outputs (traceable)", expanded=False):
                st.code(tools.strip(), language="markdown")
            st.markdown(
                f'<div class="answer-block">Answer:<br>{answer.strip()}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="chat-bubble-bot">{content}</div>', unsafe_allow_html=True
            )

st.write("---")

# ---------- Chat input row ----------
prefill = st.session_state.pop("_prefill", "") if "_prefill" in st.session_state else ""
user_q = None
if prefill and (
    "_submit_trigger" in st.session_state and st.session_state.pop("_submit_trigger")
):
    user_q = prefill
else:
    user_q = st.chat_input(
        placeholder="Ask your question here… e.g., Which state had more total crop production in 2014 — Tamil Nadu or Gujarat",
        key="chat_input",
    )

if user_q:
    st.markdown(f'<div class="chat-bubble-user">{user_q}</div>', unsafe_allow_html=True)
    st.session_state.messages.append({"role": "user", "content": user_q})

    with st.spinner("Thinking…"):
        bot_text = run_conversation_groq(user_q)

    with st.empty():
        buf = ""
        for line in bot_text.splitlines():
            buf += line + "\n"
            time.sleep(0.02)
            st.markdown(
                f'<div class="chat-bubble-bot small">{buf}▌</div>',
                unsafe_allow_html=True,
            )
        st.markdown(
            f'<div class="chat-bubble-bot">{bot_text}</div>', unsafe_allow_html=True
        )

    st.session_state.messages.append({"role": "assistant", "content": bot_text})

# ---------- Utility row ----------
left, _, right = st.columns([0.25, 0.5, 0.25])
with left:
    if st.button("🧹 Clear Chat"):
        st.session_state.messages = []
        st.rerun()
with right:
    st.markdown(
        '<div class="footer-note">Built for the Bharat Digital Fellowship — Project Samarth.</div>',
        unsafe_allow_html=True,
    )
