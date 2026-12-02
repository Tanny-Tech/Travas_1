from google import genai
from dotenv import load_dotenv
import streamlit as st

load_dotenv()
client = genai.Client()
st.set_page_config(
    page_title="Travas",
    page_icon="✈️",
    layout="centered",
)

st.set_page_config(page_title="Travel Assistant", page_icon="✈️", layout="centered")

# Black & Emerald Green Textured Theme (using only Streamlit's built-in st.markdown)
st.markdown(
    """
    <style>
    .stApp {
        background-color: #070b09;
        background-image:
            radial-gradient(circle at 18% 12%, rgba(16, 185, 129, 0.16), transparent 42%),
            radial-gradient(circle at 85% 88%, rgba(5, 150, 105, 0.12), transparent 45%),
            radial-gradient(rgba(16, 185, 129, 0.14) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 22px 22px;
        color: #e6f4ed;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    h1 {
        color: #34d399 !important;
        letter-spacing: -0.5px;
    }

    .stCaption {
        color: #86efac !important;
        font-style: italic;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(13, 24, 19, 0.92), rgba(8, 15, 12, 0.96));
        border: 1px solid rgba(16, 185, 129, 0.35) !important;
        border-radius: 14px !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(52, 211, 153, 0.12);
    }

    .stTextInput input, .stNumberInput input, [data-baseweb="select"] > div {
        background-color: #0c1612 !important;
        color: #ecfdf5 !important;
        border: 1px solid rgba(16, 185, 129, 0.35) !important;
        border-radius: 8px !important;
    }

    button[kind="primary"] {
        background: linear-gradient(135deg, #10b981, #059669) !important;
        color: #03130c !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
    }

    button[kind="primary"]:hover {
        background: linear-gradient(135deg, #34d399, #10b981) !important;
    }

    button[kind="secondary"] {
        background-color: #0f1d17 !important;
        color: #6ee7b7 !important;
        border: 1px solid rgba(16, 185, 129, 0.35) !important;
        border-radius: 8px !important;
    }

    [data-testid="stChatMessage"] {
        background-color: rgba(12, 22, 18, 0.85) !important;
        border: 1px solid rgba(16, 185, 129, 0.22);
        border-radius: 12px;
    }

    [data-testid="stChatInput"] > div {
        background-color: #0c1612 !important;
        border: 1px solid rgba(16, 185, 129, 0.35) !important;
        border-radius: 12px !important;
    }

    hr {
        border-color: rgba(16, 185, 129, 0.25) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✈️ Travel Assistant")
st.caption('"Travel is the only thing you buy that makes you richer."')
st.divider()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_interaction_id" not in st.session_state:
    st.session_state.last_interaction_id = None

with st.container(border=True):
    st.subheader("Travel Assistance")
    destination = st.text_input(
        "Destination",
        placeholder="Enter destination name (e.g., Udaipur, Tokyo, Manali)",
    )

    col1, col2 = st.columns(2)
    with col1:
        relation = st.selectbox(
            "Traveling with (Companion Type)",
            options=["Solo", "Friends", "Couple", "Wife", "Family"],
            index=1,
        )
    with col2:
        default_persons = 1 if relation == "Solo" else (2 if relation in ["Couple", "Wife"] else 4)
        num_persons = st.number_input(
            "Number of persons",
            min_value=1,
            max_value=50,
            value=default_persons,
            step=1,
            disabled=(relation == "Solo"),
        )

    col_btn1, col_btn2 = st.columns([3, 1])
    with col_btn1:
        ask_btn = st.button("Ask Travel Assistant", type="primary", use_container_width=True)
    with col_btn2:
        clear_btn = st.button("Clear Chat", use_container_width=True)

if clear_btn:
    st.session_state.messages = []
    st.session_state.last_interaction_id = None
    st.rerun()

if st.session_state.messages:
    st.divider()
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def send_and_stream(user_prompt: str):
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        output_box = st.empty()
        full_text = ""

        kwargs = {
            "model": "gemini-3.5-flash-lite",
            "input": user_prompt,
            "stream": True,
        }
        if st.session_state.last_interaction_id:
            kwargs["previous_interaction_id"] = st.session_state.last_interaction_id

        stream = client.interactions.create(**kwargs)

        for event in stream:
            if hasattr(event, "interaction") and getattr(event.interaction, "id", None):
                st.session_state.last_interaction_id = event.interaction.id
            if event.event_type == "step.delta" and event.delta.type == "text":
                full_text += event.delta.text
                output_box.markdown(full_text)

    st.session_state.messages.append({"role": "assistant", "content": full_text})


if ask_btn:
    if not destination.strip():
        st.warning("Please enter a destination first.")
    else:
        final_persons = 1 if relation == "Solo" else num_persons
        initial_query = (
            f"Act as a travel assistant. Destination: {destination.strip()}, "
            f"Number of persons: {final_persons}, Relation/companions: {relation}. "
            f"Provide a helpful travel plan and tips tailored to them."
            "Your ans should be in point format which should mainly include "
            "the travaling flow chart,ways of travelling ,money,any guide requiered or not"
        )
        if not st.session_state.messages:
            st.divider()
        send_and_stream(initial_query)

chat_prompt = st.chat_input("Start a conversation or ask a follow-up question...")
if chat_prompt:
    if not st.session_state.messages:
        st.divider()
    send_and_stream(chat_prompt)