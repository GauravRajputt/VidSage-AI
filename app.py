
import streamlit as st
import time
from datetime import datetime

from main import run_pipeline
from core.rag_engine import ask_question


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Video Assistant | Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */

.stApp {
    background: #090d18;
    color: #e5e7eb;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #0d1322;
    border-right: 1px solid #202a40;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

/* Typography */

h1, h2, h3 {
    color: #f8fafc !important;
    letter-spacing: -0.5px;
}

p, label {
    color: #aab5ca;
}

/* Hero section */

.hero {
    background: linear-gradient(
        120deg,
        #171b38 0%,
        #17284a 55%,
        #18213b 100%
    );
    border: 1px solid #34436a;
    border-radius: 20px;
    padding: 35px;
    margin-bottom: 28px;
    position: relative;
}

.hero-tag {
    display: inline-block;
    background: #292a55;
    color: #b9baff;
    border: 1px solid #5555a2;
    border-radius: 20px;
    padding: 6px 13px;
    font-size: 12px;
    margin-bottom: 18px;
}

.hero h1 {
    font-size: 35px;
    font-weight: 750;
    margin-bottom: 10px;
}

.hero p {
    font-size: 15px;
    color: #b9c5dc;
}

/* Cards */

.metric-card {
    background: #111a2c;
    border: 1px solid #25334d;
    border-radius: 15px;
    padding: 20px;
    min-height: 110px;
}

.metric-label {
    font-size: 12px;
    color: #91a0bb;
    margin-bottom: 12px;
}

.metric-value {
    font-size: 25px;
    font-weight: 700;
    color: #f8fafc;
}

/* Section cards */

.section-card {
    background: #111827;
    border: 1px solid #27334a;
    border-radius: 15px;
    padding: 23px;
    margin-bottom: 18px;
}

/* Buttons */

.stButton > button {
    background: linear-gradient(90deg, #6555e9, #4779ed);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 11px 20px;
    font-weight: 650;
    min-height: 45px;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #7969ff, #588aff);
    border: none;
    color: white;
    transform: translateY(-2px);
}

/* Inputs */

.stTextInput input, .stTextArea textarea {
    background: #111a2c !important;
    color: white !important;
    border: 1px solid #34415c !important;
    border-radius: 10px !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #111a2c;
    border-color: #34415c;
    border-radius: 10px;
    color: white;
}

/* Tabs */

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    border-bottom: 1px solid #29344b;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #9baac3;
    border-radius: 8px 8px 0 0;
}

.stTabs [aria-selected="true"] {
    color: #a9a1ff !important;
    border-bottom: 2px solid #8575ff !important;
}

/* Chat */

div[data-testid="stChatMessage"] {
    background: #111a2c;
    border: 1px solid #26334a;
    border-radius: 14px;
    padding: 12px;
}

/* Dividers */

hr {
    border-color: #27334a;
}

/* Download buttons */

.stDownloadButton button {
    background: #18243a;
    border: 1px solid #45577a;
    border-radius: 9px;
    color: #dce5f5;
}

.stDownloadButton button:hover {
    background: #263653;
    color: white;
    border-color: #697da6;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "processing" not in st.session_state:
    st.session_state.processing = False


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_output(data):

    if data is None:
        return "No information available."

    if isinstance(data, list):
        if not data:
            return "No items found."

        return "\n".join(
            f"{i + 1}. {item}"
            for i, item in enumerate(data)
        )

    if isinstance(data, dict):
        return "\n".join(
            f"**{key}:** {value}"
            for key, value in data.items()
        )

    return str(data)


def create_download(content, filename, label):

    st.download_button(
        label=label,
        data=str(content),
        file_name=filename,
        mime="text/plain",
        use_container_width=True
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("""
    <div style="padding: 10px 0 25px 0;">

        <div style="font-size: 27px; font-weight: 800;
                    color: white;">
            ◈ Video<span style="color:#8b7cff;">AI</span>
        </div>

        <div style="font-size: 11px; color:#8190ad;
                    letter-spacing:2px; margin-top:5px;">
            INTELLIGENCE STUDIO
        </div>

    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### WORKSPACE")

    st.markdown("""
    <div style="
        background:#202447;
        border:1px solid #4a4d88;
        padding:12px;
        border-radius:10px;
        color:#c7c5ff;
        margin-bottom:12px;
    ">
        ◈ &nbsp; Video Intelligence
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### CAPABILITIES")

    st.markdown("""
    <div style="line-height:2.5; color:#aab5ca;
                font-size:14px;">
        🎙️ &nbsp; Audio Transcription<br>
        🧠 &nbsp; AI Summarization<br>
        ✅ &nbsp; Action Extraction<br>
        🔑 &nbsp; Decision Detection<br>
        💬 &nbsp; RAG Conversation
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### SESSION STATUS")

    if st.session_state.result:
        st.success("Analysis completed")
    else:
        st.info("Ready for a new analysis")

    st.markdown(
        "<div style='font-size:11px;color:#687993;'>"
        "AI Video Assistant v1.0<br>"
        "Powered by Generative AI"
        "</div>",
        unsafe_allow_html=True
    )


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

st.markdown("""
<div class="hero">

    <div class="hero-tag">
        ✦ AI-POWERED VIDEO INTELLIGENCE
    </div>

    <h1>Turn Videos Into Intelligence.</h1>

    <p>
        Transform YouTube videos and local media into structured
        insights, intelligent summaries, actionable tasks and
        interactive AI conversations.
    </p>

</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# VIDEO INPUT SECTION
# --------------------------------------------------

st.markdown("## Start a new analysis")

st.markdown(
    "Provide your video source and let AI do the rest."
)

with st.container():

    col1, col2 = st.columns([3, 1])

    with col1:
        source = st.text_input(
            "VIDEO SOURCE",
            placeholder="Paste YouTube URL or enter local file path...",
            help="Enter a supported YouTube URL or local media file path."
        )

    with col2:
        language = st.selectbox(
            "TRANSCRIPTION LANGUAGE",
            ["english", "hinglish"]
        )

    start_analysis = st.button(
        "✦  Analyze Video",
        use_container_width=True
    )


# --------------------------------------------------
# RUN PIPELINE
# --------------------------------------------------

if start_analysis:

    if not source.strip():

        st.warning("Please enter a YouTube URL or local file path.")

    else:

        st.session_state.result = None
        st.session_state.chat_history = []

        try:

            with st.status(
                "Initializing AI Video Intelligence...",
                expanded=True
            ) as status:

                st.write("Processing video and extracting audio...")

                result = run_pipeline(
                    source.strip(),
                    language
                )

                status.update(
                    label="Video analysis completed successfully!",
                    state="complete",
                    expanded=False
                )

            st.session_state.result = result

            st.success("Your video intelligence report is ready!")

        except Exception as e:

            st.error(f"An error occurred: {str(e)}")


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if st.session_state.result:

    result = st.session_state.result

    st.divider()

    # Title

    st.markdown("## 📊 Intelligence Dashboard")

    st.markdown(
        f"<div style='font-size:25px;font-weight:700;"
        f"color:#c6c1ff;margin-bottom:15px;'>"
        f"{result['title']}</div>",
        unsafe_allow_html=True
    )

    # Metrics

    transcript_length = len(result.get("transcript", ""))

    action_count = (
        len(result["action_items"])
        if isinstance(result["action_items"], list)
        else 0
    )

    decision_count = (
        len(result["key_decisions"])
        if isinstance(result["key_decisions"], list)
        else 0
    )

    c1, c2, c3 = st.columns(3)

    metrics = [
        (c1, "TRANSCRIPT CHARACTERS", f"{transcript_length:,}"),
        (c2, "ACTION ITEMS", str(action_count)),
        (c3, "KEY DECISIONS", str(decision_count))
    ]

    for col, label, value in metrics:

        with col:

            st.markdown(f"""
            <div class="metric-card">

                <div class="metric-label">{label}</div>

                <div class="metric-value">{value}</div>

            </div>
            """, unsafe_allow_html=True)

    st.write("")

    # Navigation tabs

    summary_tab, transcript_tab, actions_tab, decisions_tab, questions_tab, chat_tab = st.tabs([
        "✦ Summary",
        "📄 Transcript",
        "✅ Action Items",
        "🔑 Decisions",
        "❓ Questions",
        "💬 AI Chat"
    ])

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    with summary_tab:

        st.markdown("### AI-generated summary")

        st.markdown(
            '<div class="section-card">',
            unsafe_allow_html=True
        )

        st.markdown(format_output(result["summary"]))

        st.markdown('</div>', unsafe_allow_html=True)

        create_download(
            result["summary"],
            "video_summary.txt",
            "⬇ Download Summary"
        )

    # --------------------------------------------------
    # TRANSCRIPT
    # --------------------------------------------------

    with transcript_tab:

        st.markdown("### Complete video transcript")

        st.text_area(
            "Transcript",
            value=result["transcript"],
            height=450,
            disabled=True,
            label_visibility="collapsed"
        )

        create_download(
            result["transcript"],
            "video_transcript.txt",
            "⬇ Download Transcript"
        )

    # --------------------------------------------------
    # ACTION ITEMS
    # --------------------------------------------------

    with actions_tab:

        st.markdown("### Extracted action items")

        st.markdown(
            '<div class="section-card">',
            unsafe_allow_html=True
        )

        st.markdown(format_output(result["action_items"]))

        st.markdown('</div>', unsafe_allow_html=True)

        create_download(
            format_output(result["action_items"]),
            "action_items.txt",
            "⬇ Download Action Items"
        )

    # --------------------------------------------------
    # KEY DECISIONS
    # --------------------------------------------------

    with decisions_tab:

        st.markdown("### Important key decisions")

        st.markdown(
            '<div class="section-card">',
            unsafe_allow_html=True
        )

        st.markdown(format_output(result["key_decisions"]))

        st.markdown('</div>', unsafe_allow_html=True)

        create_download(
            format_output(result["key_decisions"]),
            "key_decisions.txt",
            "⬇ Download Decisions"
        )

    # --------------------------------------------------
    # OPEN QUESTIONS
    # --------------------------------------------------

    with questions_tab:

        st.markdown("### Unanswered questions")

        st.markdown(
            '<div class="section-card">',
            unsafe_allow_html=True
        )

        st.markdown(format_output(result["open_questions"]))

        st.markdown('</div>', unsafe_allow_html=True)

        create_download(
            format_output(result["open_questions"]),
            "open_questions.txt",
            "⬇ Download Questions"
        )

    # --------------------------------------------------
    # RAG CHAT
    # --------------------------------------------------

    with chat_tab:

        st.markdown("### Chat with your video")

        st.caption(
            "Ask questions and get answers based on the processed video."
        )

        # Display previous messages

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input

        question = st.chat_input(
            "Ask anything about your video..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("AI is thinking..."):

                    try:

                        answer = ask_question(
                            result["rag_chain"],
                            question
                        )

                        st.markdown(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": str(answer)
                        })

                    except Exception as e:

                        st.error(f"Chat error: {str(e)}")


# --------------------------------------------------
# EMPTY STATE
# --------------------------------------------------

else:

    st.write("")

    st.markdown("""
    <div style="
        background:#101827;
        border:1px dashed #34415c;
        border-radius:18px;
        padding:45px 20px;
        text-align:center;
        margin-top:20px;
    ">

        <div style="font-size:45px;">🎬</div>

        <h3 style="margin-top:15px;">
            Your workspace is ready
        </h3>

        <p style="color:#8998b3;">
            Enter a video source above to generate your
            first AI-powered intelligence report.
        </p>

    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<br><br>

<div style="
    border-top:1px solid #26334a;
    padding-top:20px;
    text-align:center;
    color:#65748f;
    font-size:12px;
">
    AI VIDEO ASSISTANT · BUILT WITH GENERATIVE AI
    <br>
    Transforming unstructured video into structured intelligence.
</div>

""", unsafe_allow_html=True)
