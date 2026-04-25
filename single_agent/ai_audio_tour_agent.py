import streamlit as st
import asyncio
from manager import SingleTourManager
from agents import set_default_openai_key
import requests


def tts(text):
    from pathlib import Path
    from openai import OpenAI
    import os

    api_key = st.session_state.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("OpenAI API key is not set. Please enter your API key in the sidebar.")
        return None

    client = OpenAI(api_key=api_key)
    speech_file_path = Path(__file__).parent / "speech_tour_single.mp3"

    response = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="nova",
        input=text,
        instructions="""You are a friendly and engaging tour guide. Speak naturally and 
        conversationally, as if you're walking alongside the visitor. Use a warm, inviting 
        tone throughout. Avoid robotic or formal language. Make the tour feel like a casual 
        conversation with a knowledgeable friend. Use natural transitions between topics and 
        maintain an enthusiastic but relaxed pace."""
    )
    response.stream_to_file(speech_file_path)
    return speech_file_path


def search_locations(query: str) -> list[dict]:
    if not query or len(query.strip()) < 2:
        return []
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": query, "format": "json", "limit": 6, "addressdetails": 1},
            headers={"User-Agent": "AIAudioTourAgent/1.0"},
            timeout=5,
        )
        if response.status_code == 200:
            results = response.json()
            suggestions = []
            for r in results:
                addr = r.get("address", {})
                parts = [
                    addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county") or r.get("name"),
                    addr.get("state"),
                    addr.get("country"),
                ]
                label = ", ".join(p for p in parts if p)
                if label:
                    suggestions.append({"label": label, "display_name": r.get("display_name", label)})
            seen = set()
            unique = []
            for s in suggestions:
                if s["label"] not in seen:
                    seen.add(s["label"])
                    unique.append(s)
            return unique
        return []
    except Exception:
        return []


def run_async(func, *args, **kwargs):
    try:
        return asyncio.run(func(*args, **kwargs))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(func(*args, **kwargs))


# ── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Audio Tour — Single Agent",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🔑 Settings")
    api_key = st.text_input("OpenAI API Key:", type="password")
    if api_key:
        st.session_state["OPENAI_API_KEY"] = api_key
        st.success("API key saved!")
        set_default_openai_key(api_key)
    else:
        st.warning("Please enter your OpenAI API key to use the application.")

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🎙️ AI Audio Tour Agent — Single Agent")
st.info("⚡ **Single Agent mode** — one GPT-4o agent handles the entire tour end-to-end. Compare with the Multi-Agent version to see the difference!")

# ── Layout ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📍 Where would you like to explore?")

    location_query = st.text_input(
        "Location Search",
        placeholder="Type a city, landmark, or place (e.g. Austin, Colosseum)...",
        label_visibility="collapsed",
        key="location_query"
    )

    if location_query:
        search_results = search_locations(location_query)
        if search_results:
            location_options = [r["label"] for r in search_results]
            selected_location = st.selectbox(
                "Select the correct location:",
                options=location_options,
                index=0,
                help="Choose the exact place you want to explore",
            )
            st.session_state["confirmed_location"] = selected_location
            st.success(f"📍 Confirmed: **{selected_location}**")
        else:
            st.warning("⚠️ No locations found. Try a different search term.")
            st.session_state["confirmed_location"] = ""
    else:
        st.session_state.setdefault("confirmed_location", "")

    location = st.session_state.get("confirmed_location", "")

    st.markdown("### 🎯 What interests you?")
    interests = st.multiselect(
        "Select your interests:",
        options=["History", "Architecture", "Culinary", "Culture"],
        default=["History", "Architecture"],
        help="The single agent will cover all selected topics in one pass",
        label_visibility="collapsed"
    )
    if interests:
        st.success(f"Selected interests: {', '.join(interests)}")

with col2:
    st.markdown("### ⏱️ Tour Settings")
    duration = 10  # Fixed at 10 min for eval experiment
    st.info("⏱️ **Duration locked at 10 minutes** for eval experiment")

    st.markdown("### 🤖 Agent Info")
    with st.container(border=True):
        st.markdown("**Model:** `gpt-4o`")
        st.markdown("**Agents used:** `1`")
        st.markdown("**Approach:** Single agent does planning, research, and writing in one pass")
        st.caption("Compare with Multi-Agent app on port 8501")

# ── Generate Button ───────────────────────────────────────────────────────────
if st.button("🎙️ Generate Tour", type="primary"):
    if "OPENAI_API_KEY" not in st.session_state:
        st.error("Please enter your OpenAI API key in the sidebar.")
    elif not location:
        st.error("Please enter and confirm a location.")
    elif not interests:
        st.error("Please select at least one interest.")
    else:
        st.info(f"🎯 Generating tour for: **{location}**")
        st.info(f"📝 Interests: {', '.join(interests)}")
        st.info(f"⏱️ Duration: {duration} minutes")

        with st.spinner(f"🤖 Single agent is researching and writing your tour of {location}..."):
            mgr = SingleTourManager()
            tour_data = run_async(mgr.run, location, interests, duration)

        SECTION_ICONS = {
            "Architecture": "🏛️",
            "History": "📜",
            "Culture": "🎭",
            "Culinary": "🍽️",
        }

        st.markdown("---")
        st.markdown(f"## 🎙️ Your Audio Tour: {location}")

        with st.container(border=True):
            st.markdown("### 👋 Welcome")
            st.markdown(tour_data["introduction"])

        for section_name in tour_data.get("section_order", []):
            icon = SECTION_ICONS.get(section_name, "📍")
            content = tour_data["sections"][section_name]
            with st.container(border=True):
                st.markdown(f"### {icon} {section_name}")
                st.markdown(content)

        with st.container(border=True):
            st.markdown("### 🌟 Wrapping Up")
            st.markdown(tour_data["conclusion"])

        st.markdown("---")

        with st.expander("📄 Full Transcript", expanded=False):
            st.text_area("", value=tour_data["full_text"], height=300, label_visibility="collapsed")

        # ── TTS DISABLED FOR EVAL (re-enable after experiment) ──────────────
        # if tour_data["full_text"]:
        #     with st.spinner("🎙️ Generating audio..."):
        #         progress_bar = st.progress(0)
        #         tour_audio = tts(tour_data["full_text"])
        #         progress_bar.progress(100)
        #     if tour_audio:
        #         st.markdown("### 🎧 Listen to Your Tour")
        #         st.audio(tour_audio, format="audio/mp3")
        #         with open(tour_audio, "rb") as file:
        #             st.download_button(
        #                 label="📥 Download Audio Tour",
        #                 data=file,
        #                 file_name=f"{location.lower().replace(' ', '_')}_single_agent_tour.mp3",
        #                 mime="audio/mp3"
        #             )
        # ── END TTS DISABLED ─────────────────────────────────────────────────

        # Tour statistics (always shown)
        if tour_data["full_text"]:
            st.markdown("### 📊 Tour Statistics")
            word_count = len(tour_data["full_text"].split())
            estimated_duration = word_count / 150

            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Word Count", word_count)
            with sc2:
                st.metric("Estimated Duration", f"{estimated_duration:.1f} min")
            with sc3:
                st.metric("Sections Covered", len(tour_data.get("section_order", [])))

            st.info("🔇 Audio generation is disabled during eval mode. Re-enable TTS in the code when ready.")
        else:
            st.error("Failed to generate tour content. Please try again.")
