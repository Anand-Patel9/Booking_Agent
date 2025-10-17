import os
import streamlit as st
from groq import Groq
import datetime
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()  

# Get API key from environment
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error("GROQ_API_KEY environment variable is missing. Please set it in your .env file.")
    st.stop()

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# UI Setup
st.set_page_config(
    page_title="AI Appointment Scheduler",
    page_icon="🗓️",
    layout="centered"
)

# Custom Styles
st.markdown("""  
    <style>
    .stApp {
        background: #111111 !important;
        color: #f5f5f5 !important;
        font-family: 'Segoe UI', sans-serif;
    }
    .appointment-card {
        background-color: #222222 !important;
        color: #f5f5f5 !important;
        padding: 1.5em;
        border-radius: 12px;
        box-shadow: 0px 2px 8px rgba(0,0,0,0.25);
        margin-top: 20px;
    }
    .stButton button {
        background-color: #0078D7 !important;
        color: white !important;
        border-radius: 8px !important;
        font-size: 16px !important;
        padding: 0.5em 1.2em !important;
    }
    h1, h2, h3, h4, h5, h6, label, .stTextInput, .stDateInput, .stTimeInput, .stSelectbox, .stTextArea {
        color: #f5f5f5 !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🗓️ AI Appointment Scheduler")
st.write("Book your appointments easily. Powered by **Groq API**.")

with st.container():
    st.markdown("<div class='appointment-card'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name", placeholder="John Doe")
        email = st.text_input("Email Address", placeholder="john@example.com")
    with col2:
        date = st.date_input("Preferred Date", datetime.date.today())
        time = st.time_input("Preferred Time", datetime.datetime.now().time())
    appointment_type = st.selectbox(
        "Type of Appointment",
        ["Consultation", "Follow-up", "Demo Session", "Other"],
        index=0
    )
    notes = st.text_area("Additional Notes", placeholder="Mention purpose, details, etc.")
    st.markdown("</div>", unsafe_allow_html=True)

if st.button("Confirm Booking"):
    # Validate required fields
    if not name or not email:
        st.error("Please provide both name and email.")
    else:
        with st.spinner('Scheduling your appointment...'):
            messages = [
                {
                    "role": "system",
                    "content": "You are an AI assistant that schedules appointments and confirms details professionally."
                },
                {
                    "role": "user",
                    "content": (
                        f"Book an appointment for {name} ({email}) on {date} at {time}. "
                        f"Type: {appointment_type}. Notes: {notes}"
                    )
                },
            ]
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=messages,
                )
            except Exception as e:
                st.error(f"Error while contacting Groq API: {e}")
                st.stop()

            choice = response.choices[0]
            msg = getattr(choice, "message", None)
            if msg is None:
                # fallback: maybe the choice itself is dict-like
                ai_reply = choice.get("message", {}).get("content") if isinstance(choice, dict) else None
            else:
                ai_reply = getattr(msg, "content", None)
                if ai_reply is None and isinstance(msg, dict):
                    ai_reply = msg.get("content")

            st.success("✅ Appointment Scheduled Successfully!")
            st.write(ai_reply if ai_reply is not None else "(No assistant response)")

            with st.expander("Appointment Summary"):
                st.markdown(f"""
                **Name:** {name}  
                **Email:** {email}  
                **Date:** {date}  
                **Time:** {time.strftime('%I:%M %p')}  
                **Type:** {appointment_type}  
                **Notes:** {notes}
                """)