import streamlit as st
import asyncio
from manager import TourManager
from agents import set_default_openai_key
from agent import DynamicAgentFactory
import json
import requests

def tts(text):
    from pathlib import Path
    from openai import OpenAI
    import os

    # Get API key from session state or environment
    api_key = st.session_state.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("OpenAI API key is not set. Please enter your API key in the sidebar.")
        return None
    
    client = OpenAI(api_key=api_key)
    speech_file_path = Path(__file__).parent / f"speech_tour.mp3"
        
    response = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="nova",
        input=text,
        instructions="""You are a friendly and engaging tour guide. Speak naturally and conversationally, as if you're walking alongside the visitor. 
        Use a warm, inviting tone throughout. Avoid robotic or formal language. Make the tour feel like a casual conversation with a knowledgeable friend.
        Use natural transitions between topics and maintain an enthusiastic but relaxed pace."""
        )
    response.stream_to_file(speech_file_path)
    return speech_file_path

def search_locations(query: str) -> list[dict]:
    """Search for locations using OpenStreetMap Nominatim API (free, no key needed)"""
    if not query or len(query.strip()) < 2:
        return []
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": query,
                "format": "json",
                "limit": 6,
                "addressdetails": 1,
            },
            headers={"User-Agent": "AIAudioTourAgent/1.0"},
            timeout=5,
        )
        if response.status_code == 200:
            results = response.json()
            suggestions = []
            for r in results:
                addr = r.get("address", {})
                # Build a clean label like "Austin, Texas, United States"
                parts = [
                    addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county") or r.get("name"),
                    addr.get("state"),
                    addr.get("country"),
                ]
                label = ", ".join(p for p in parts if p)
                if label:
                    suggestions.append({"label": label, "display_name": r.get("display_name", label)})
            # Deduplicate by label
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

# Set page config for a better UI
st.set_page_config(
    page_title="AI Audio Tour Agent",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Sidebar for API key
with st.sidebar:
    st.title("🔑 Settings")
    api_key = st.text_input("OpenAI API Key:", type="password")
    if api_key:
        st.session_state["OPENAI_API_KEY"] = api_key
        st.success("API key saved!")
        # Set the API key for the agents
        set_default_openai_key(api_key)
    else:
        st.warning("Please enter your OpenAI API key to use the application.")

# Main content
st.title("🎧 AI Audio Tour Agent")
st.markdown("""
    <div class='welcome-card'>
        <h3>Welcome to your personalized audio tour guide!</h3>
        <p>I'll help you explore any location with an engaging, natural-sounding tour tailored to your interests.</p>
        <p><strong>🆕 New:</strong> Now supports custom interests! Try "street art", "local markets", "rooftop bars", or any interest you have!</p>
    </div>
""", unsafe_allow_html=True)

# Show popular custom interests
with st.expander("🔥 Popular Custom Interests - Click for inspiration!"):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**🎨 Arts & Culture**")
        st.caption("• Street Art & Murals")
        st.caption("• Local Galleries")
        st.caption("• Street Performers")
        st.caption("• Cultural Centers")
    with col2:
        st.markdown("**🍸 Food & Drink**")
        st.caption("• Craft Breweries")
        st.caption("• Rooftop Bars")
        st.caption("• Food Trucks")
        st.caption("• Local Markets")
    with col3:
        st.markdown("**🌿 Unique Experiences**")
        st.caption("• Hidden Speakeasies")
        st.caption("• Urban Gardens")
        st.caption("• Photography Spots")
        st.caption("• Vintage Shops")

# Create a clean layout with cards
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📍 Where would you like to explore?")

    # --- Location search with validation ---
    location_query = st.text_input(
        "Location Search",
        placeholder="Type a city, landmark, or place (e.g. Austin, Colosseum)...",
        label_visibility="collapsed",
        key="location_query"
    )

    # Search button + results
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
            # Store confirmed location in session state
            st.session_state["confirmed_location"] = selected_location
            st.success(f"📍 Confirmed: **{selected_location}**")
        else:
            st.warning("⚠️ No locations found. Try a different search term.")
            st.session_state["confirmed_location"] = ""
    else:
        st.session_state.setdefault("confirmed_location", "")

    # Derive the final location variable used later
    location = st.session_state.get("confirmed_location", "")
    
    st.markdown("### 🎯 What interests you?")
    
    # Multi-modal interest selection
    interest_mode = st.radio(
        "How would you like to choose your interests?",
        ["Quick Select", "Custom Interests", "Mixed Selection"]
    )
    
    if interest_mode == "Quick Select":
        interests = st.multiselect(
            "Select from popular interests:",
            options=["History", "Architecture", "Culinary", "Culture", "Street Art", "Sustainability", "Nightlife", "Local Markets", "Music Venues", "Outdoor Activities", "Photography Spots", "Hidden Gems"],
            default=["History", "Architecture"],
            help="Select the topics you'd like to learn about",
            label_visibility="collapsed"
        )
    elif interest_mode == "Custom Interests":
        custom_interests_input = st.text_area(
            "Describe your interests:",
            placeholder="e.g., street art, local food markets, rooftop bars, sustainable architecture, jazz clubs, hidden speakeasies...",
            help="Enter your interests separated by commas",
            label_visibility="collapsed"
        )
        
        if custom_interests_input:
            # Parse custom interests
            interests = [interest.strip() for interest in custom_interests_input.split(',')]
            st.write("**Your interests:**", ", ".join(interests))
        else:
            interests = []
    else:  # Mixed Selection
        # Standard interests
        standard_interests = st.multiselect(
            "Standard interests:",
            options=["History", "Architecture", "Culinary", "Culture"],
            default=["History"],
            label_visibility="collapsed"
        )
        
        # Custom interests
        custom_interests_input = st.text_input(
            "Additional custom interests (comma-separated):",
            placeholder="e.g., street art, local markets, nightlife",
            label_visibility="collapsed"
        )
        
        interests = standard_interests.copy()
        if custom_interests_input:
            custom_interests = [interest.strip() for interest in custom_interests_input.split(',')]
            interests.extend(custom_interests)
    
    # Show selected interests
    if interests:
        st.success(f"Selected interests: {', '.join(interests)}")

with col2:
    st.markdown("### ⏱️ Tour Settings")
    duration = 10  # Fixed at 10 min for eval experiment
    st.info("⏱️ **Duration locked at 10 minutes** for eval experiment")
    
    st.markdown("### 🎙️ Voice Settings")
    voice_style = st.selectbox(
        "Guide's Voice Style",
        options=["Friendly & Casual", "Professional & Detailed", "Enthusiastic & Energetic"],
        help="Select the personality of your tour guide"
    )
    
    # Interest examples and suggestions
    st.markdown("### 💡 Interest Examples")
    st.info("**Popular Custom Interests:**")
    example_interests = [
        "Street Art & Murals", "Rooftop Bars", "Local Markets", "Jazz Venues", 
        "Sustainable Architecture", "Hidden Speakeasies", "Photography Spots",
        "Vintage Shops", "Food Trucks", "Underground Music", "Urban Gardens"
    ]
    
    for i in range(0, len(example_interests), 2):
        col2a, col2b = st.columns(2)
        with col2a:
            if i < len(example_interests):
                st.caption(f"• {example_interests[i]}")
        with col2b:
            if i + 1 < len(example_interests):
                st.caption(f"• {example_interests[i + 1]}")
    
    st.markdown("### 🌟 Pro Tips")
    st.caption("• Mix standard and custom interests for best results")
    st.caption("• Be specific: 'craft breweries' vs 'drinking'")
    st.caption("• Include context: 'family-friendly parks'")
    st.caption("• Try seasonal interests: 'Christmas markets'")

# Generate Tour Button
if st.button("🎧 Generate Tour", type="primary"):
    if "OPENAI_API_KEY" not in st.session_state:
        st.error("Please enter your OpenAI API key in the sidebar.")
    elif not location:
        st.error("Please enter a location.")
    elif not interests:
        st.error("Please select at least one interest.")
    else:
        # Show what's being generated
        st.info(f"🎯 Generating tour for: **{location}**")
        st.info(f"📝 Interests: {', '.join(interests)}")
        st.info(f"⏱️ Duration: {duration} minutes")
        
        with st.spinner(f"Creating your personalized tour of {location}..."):
            mgr = TourManager()
            tour_data = run_async(
                mgr.run, location, interests, duration
            )

            # Section icons map
            SECTION_ICONS = {
                "Architecture": "🏛️",
                "History": "📜",
                "Culture": "🎭",
                "Culinary": "🍽️",
                "Street Art": "🎨",
                "Nightlife": "🌙",
                "Local Markets": "🛍️",
                "Music Venues": "🎵",
                "Outdoor Activities": "🌿",
                "Photography Spots": "📸",
                "Hidden Gems": "💎",
                "Sustainability": "♻️",
            }

            st.markdown("---")
            st.markdown(f"## 🎧 Your Audio Tour: {location}")

            # Introduction card
            with st.container(border=True):
                st.markdown("### � Welcome")
                st.markdown(tour_data["introduction"])

            # Section cards
            for section_name in tour_data.get("section_order", []):
                icon = SECTION_ICONS.get(section_name, "📍")
                content = tour_data["sections"][section_name]
                with st.container(border=True):
                    st.markdown(f"### {icon} {section_name}")
                    st.markdown(content)

            # Conclusion card
            with st.container(border=True):
                st.markdown("### 🌟 Wrapping Up")
                st.markdown(tour_data["conclusion"])

            st.markdown("---")

            # Collapsible full transcript
            with st.expander("📄 Full Transcript", expanded=False):
                st.text_area("", value=tour_data["full_text"], height=300, label_visibility="collapsed")

            # ── TTS DISABLED FOR EVAL (re-enable after experiment) ──────────
            # if tour_data["full_text"]:
            #     with st.spinner("🎙️ Generating audio tour..."):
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
            #                 file_name=f"{location.lower().replace(' ', '_')}_tour.mp3",
            #                 mime="audio/mp3"
            #             )
            # ── END TTS DISABLED ─────────────────────────────────────────────

            # Tour statistics (always shown)
            if tour_data["full_text"]:
                st.markdown("### 📊 Tour Statistics")
                word_count = len(tour_data["full_text"].split())
                estimated_duration = word_count / 150

                stat_col1, stat_col2, stat_col3 = st.columns(3)
                with stat_col1:
                    st.metric("Word Count", word_count)
                with stat_col2:
                    st.metric("Estimated Duration", f"{estimated_duration:.1f} min")
                with stat_col3:
                    st.metric("Sections Covered", len(tour_data.get("section_order", [])))

                st.info("� Audio generation is disabled during eval mode. Re-enable TTS in the code when ready.")
            else:
                st.error("Failed to generate tour content. Please try again.")