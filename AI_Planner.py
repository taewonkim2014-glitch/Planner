import os
from datetime import time

import streamlit as st
from model_utils import load_model


PLANNER_MODEL_ID = os.getenv("PLANNER_MODEL", "google/flan-t5-small").strip()
MAX_TASKS = 15
MAX_INPUT_TOKENS = 480


def create_plan(
    tasks: list[str],
    start_time: time,
    end_time: time,
    break_minutes: int,
) -> str:
    if not tasks:
        raise ValueError("Add at least one task to build your plan.")
    if len(tasks) > MAX_TASKS:
        raise ValueError(f"Add no more than {MAX_TASKS} tasks at a time.")
    if end_time <= start_time:
        raise ValueError("Your day must end after it starts.")

    task_list = "\n".join(f"- {task}" for task in tasks)
    prompt = (
        "Create a practical day plan from this to-do list. "
        f"Available hours: {start_time.strftime('%-I:%M %p')} to "
        f"{end_time.strftime('%-I:%M %p')}. "
        f"Include a {break_minutes}-minute break between focused work blocks. "
        "Prioritize urgent or important tasks, estimate reasonable durations, "
        "and schedule every task exactly once. Use a readable timeline with "
        "start and end times. If there is not enough time, say which tasks "
        "should move to another day. Do not invent tasks.\n"
        f"To-do list:\n{task_list}\n"
        "Day plan:"
    )

    tokenizer, model = load_model(PLANNER_MODEL_ID)
    inputs = tokenizer(prompt, return_tensors="pt", truncation=False)
    if inputs["input_ids"].shape[1] > MAX_INPUT_TOKENS:
        raise ValueError("Shorten the task list so it fits the planner's context.")

    generated = model.generate(
        **inputs,
        max_new_tokens=256,
        num_beams=4,
        no_repeat_ngram_size=3,
        early_stopping=True,
    )
    result = tokenizer.decode(generated[0], skip_special_tokens=True).strip()
    if not result:
        raise RuntimeError("The local model returned an empty plan.")
    return result


st.set_page_config(
    page_title="AI Planner · Humanly",
    page_icon="🗓️",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
    :root {
        --purple: #7357e8;
        --ink: #26233b;
        --muted: #77758a;
    }
    html, body, [class*="css"] {
        font-family: "DM Sans", sans-serif;
        color: var(--ink);
    }
    .stApp {
        background:
            radial-gradient(ellipse at 2% 2%, rgba(181,160,255,.23), transparent 30rem),
            radial-gradient(ellipse at 96% 12%, rgba(255,190,219,.25), transparent 28rem),
            linear-gradient(145deg, #fbfaff 0%, #f8f7ff 48%, #fff9fc 100%);
    }
    .block-container {
        max-width: 980px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    header[data-testid="stHeader"] { background: transparent; }
    .planner-hero {
        position: relative;
        overflow: hidden;
        padding: 2rem 2.2rem;
        margin: .4rem 0 1.2rem;
        border: 1px solid rgba(255,255,255,.38);
        border-radius: 26px;
        color: white;
        background:
            radial-gradient(circle at 85% 4%, rgba(255,255,255,.28), transparent 15rem),
            linear-gradient(112deg, #624bd1 0%, #7956e9 52%, #bb60dc 100%);
        box-shadow: 0 20px 46px rgba(100,75,205,.2);
    }
    .planner-kicker {
        display: inline-flex;
        align-items: center;
        gap: .45rem;
        padding: .38rem .72rem;
        margin-bottom: .85rem;
        border: 1px solid rgba(255,255,255,.3);
        border-radius: 999px;
        background: rgba(255,255,255,.14);
        color: rgba(255,255,255,.96);
        font-size: .73rem;
        font-weight: 700;
        letter-spacing: .09em;
        text-transform: uppercase;
    }
    .planner-hero h1 {
        margin: 0;
        color: white;
        font-family: "Manrope", sans-serif;
        font-size: clamp(2rem, 4vw, 2.8rem);
        font-weight: 800;
        letter-spacing: -.05em;
    }
    .planner-hero p {
        max-width: 620px;
        margin: .6rem 0 0;
        color: rgba(255,255,255,.9);
        font-size: 1rem;
        line-height: 1.65;
    }
    .feature-row {
        display: flex;
        flex-wrap: wrap;
        gap: .55rem;
        margin-top: 1.25rem;
    }
    .feature-pill {
        padding: .4rem .7rem;
        border: 1px solid rgba(255,255,255,.25);
        border-radius: 999px;
        background: rgba(255,255,255,.12);
        color: white;
        font-size: .78rem;
        font-weight: 600;
    }
    [data-testid="stForm"] {
        padding: 1.3rem 1.45rem 1rem;
        border: 1px solid rgba(226,220,243,.95);
        border-radius: 22px;
        background: rgba(255,255,255,.88);
        box-shadow: 0 14px 36px rgba(75,58,125,.075);
    }
    [data-testid="stTextArea"] textarea {
        min-height: 205px;
        padding: 15px;
        border: 1px solid #ede9f6;
        border-radius: 14px;
        background: #fdfcff;
        color: #37334d;
        font-size: 15px;
        line-height: 1.7;
        transition: border-color .2s, box-shadow .2s;
    }
    [data-testid="stTextArea"] textarea:focus,
    [data-testid="stTimeInput"] input:focus,
    [data-testid="stNumberInput"] input:focus {
        border-color: #9c88f1;
        box-shadow: 0 0 0 3px rgba(115,87,232,.12);
    }
    [data-testid="stTimeInput"] input,
    [data-testid="stNumberInput"] input {
        border-color: #e6e1f1;
        border-radius: 10px;
        background: white;
    }
    .stButton > button,
    [data-testid="stDownloadButton"] button {
        min-height: 48px;
        border: 0;
        border-radius: 12px;
        background: linear-gradient(105deg, #6d51df, #875de8 62%, #a852d3);
        color: white;
        font-weight: 700;
        box-shadow: 0 9px 22px rgba(103,77,210,.22);
        transition: transform .18s, box-shadow .18s;
    }
    .stButton > button:hover,
    [data-testid="stDownloadButton"] button:hover {
        border: 0;
        background: linear-gradient(105deg, #6046d2, #7950dc 62%, #9843c5);
        color: white;
        transform: translateY(-1px);
        box-shadow: 0 12px 25px rgba(103,77,210,.3);
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid rgba(226,220,243,.95) !important;
        border-radius: 20px !important;
        background: rgba(255,255,255,.9) !important;
        box-shadow: 0 12px 32px rgba(75,58,125,.065);
        padding: .9rem 1.1rem !important;
    }
    h2, h3 { color: #302a4b !important; letter-spacing: -.025em; }
    h3 { font-family: "Manrope", sans-serif !important; }
    [data-testid="stCaptionContainer"] {
        color: var(--muted);
        font-size: .85rem;
    }
    [data-testid="stAlert"] { border-radius: 13px; }
    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .planner-hero { padding: 1.45rem; border-radius: 20px; }
        [data-testid="stForm"] { padding: .9rem .8rem .7rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="planner-hero">
      <div class="planner-kicker">✦ A little more in control</div>
      <h1>Your day, thoughtfully planned.</h1>
      <p>Drop in everything on your mind. Humanly will shape it into a clear,
      realistic schedule with room to focus and recharge.</p>
      <div class="feature-row">
        <span class="feature-pill">✦ Prioritized tasks</span>
        <span class="feature-pill">◷ Time-blocked</span>
        <span class="feature-pill">♡ Built-in breaks</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    f"Planner model: {PLANNER_MODEL_ID} · Runs on this app server; no OpenAI API."
)

with st.form("planner_form"):
    st.subheader("What’s on your list?")
    st.caption("One task per line · Add up to 15 tasks")
    todo_text = st.text_area(
        "What do you need to get done?",
        placeholder="Write one task per line\nPrepare project update\nReply to client emails\nGo grocery shopping",
        height=220,
        max_chars=6_000,
    )

    start_col, end_col, break_col = st.columns(3)
    with start_col:
        start_time = st.time_input("Start your day", value=time(9, 0))
    with end_col:
        end_time = st.time_input("Finish by", value=time(17, 0))
    with break_col:
        break_minutes = st.number_input(
            "Break length (minutes)",
            min_value=0,
            max_value=90,
            value=15,
            step=5,
        )

    build_plan = st.form_submit_button("✨ Build my plan", use_container_width=True)

if build_plan:
    st.session_state.pop("planner_output", None)
    tasks = [line.strip() for line in todo_text.splitlines() if line.strip()]
    try:
        with st.spinner("Building your plan with the local AI model..."):
            plan = create_plan(tasks, start_time, end_time, int(break_minutes))
        st.session_state["planner_output"] = plan
    except (ValueError, RuntimeError, OSError) as exc:
        st.error(str(exc))

if st.session_state.get("planner_output"):
    st.subheader("✨ Your plan")
    with st.container(border=True):
        st.markdown(st.session_state["planner_output"])
    st.download_button(
        "⬇️ Download your plan",
        data=st.session_state["planner_output"],
        file_name="humanly-day-plan.txt",
        mime="text/plain",
    )
