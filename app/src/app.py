import streamlit as st
import pandas as pd
import sys
import os

# Ensure the src directory is in the Python path for local imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from predictor import predict_demand
from solver import find_valid_rooms

# --- Page Setup & Custom CSS ---
st.set_page_config(page_title="SmartStudyRoom", page_icon="🏫", layout="wide")

st.markdown("""
<style>
    /* Main App Background */
    body { background-color: #463966 !important; }
    [data-testid="stAppViewContainer"] { background-color: #463966 !important; }
    [data-testid="stHeader"] { background-color: #463966 !important; }
    [data-testid="stSidebar"] { background-color: #34274e !important; }

    /* Text & Headers */
    h1, h2, h3, p, label { color: #ffffff !important; }

    /* Input Boxes */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background-color: #ffffff !important; color: #000000 !important;
    }

    /* Buttons */
    .stButton > button {
        background-color: #5B4282 !important; color: #ffffff !important; border: none;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎓 Smart Study Room & Lab Booking Assistant")
st.markdown("Enter your request. The AI checks rules, avoids conflicts, and predicts crowd levels.")

# --- Load Data (Cached for performance) ---
@st.cache_data
def load_data():
    rooms = pd.read_excel("data/rooms.xlsx")
    bookings = pd.read_excel("data/bookings.csv.xlsx")
    # Convert Yes/No to booleans for constraint checking
    rooms["projector"] = rooms["projector"] == "Yes"
    rooms["pcs"] = rooms["pcs"] == "Yes"
    rooms["lab"] = rooms["lab"] == "Yes"
    return rooms, bookings

rooms_df, bookings_df = load_data()

# --- User Inputs ---
st.subheader(" Booking Request")
col1, col2 = st.columns(2)
with col1:
    group_size = st.number_input("👥 Number of Students", min_value=1, max_value=30, value=4)
    day = st.selectbox("📅 Preferred Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])
with col2:
    # Restrict start time to 9 AM - 5 PM (17:00) so bookings can end by 6 PM
    start_hour = st.slider("🕒 Start Time (Hour)", min_value=9, max_value=17, value=10)
    required_features = st.multiselect("🛠️ Required Features", ["Projector", "PCs", "Lab Equipment"])

# Dynamic max duration to prevent extending past 6 PM (18:00)
max_duration = 18 - start_hour
duration = st.number_input("️ Duration (hours)", min_value=1, max_value=max_duration, value=min(2, max_duration))
is_exam_week = st.checkbox("📚 Is it Exam Week?")

# Validation warning
if start_hour + duration > 18:
    st.error(f"⚠️ Booking would extend past closing time (6 PM). Maximum duration for {start_hour}:00 start is {max_duration} hour(s).")

# --- Main Logic & Display ---
if st.button("🔍 Find & Book Room", type="primary"):
    if start_hour + duration > 18:
        st.error("Please adjust your start time or duration to stay within working hours (9 AM - 6 PM).")
    else:
        with st.spinner("Checking rules & predicting crowd levels..."):
            # Call Student A's CSP Solver
            valid_rooms, rejected_reasons = find_valid_rooms(
                group_size=group_size,
                day=day,
                start_hour=start_hour,
                duration=duration,
                required_features=required_features,
                rooms_df=rooms_df,
                bookings_df=bookings_df
            )
            
        st.divider()
        
        # Display Valid Rooms
        if valid_rooms:
            st.success(f"✅ **{len(valid_rooms)} Valid Room(s) Found**")
            for room in valid_rooms:
                # Calculate historical load for the predictor
                load = group_size / room["capacity"]
                pred, conf = predict_demand(
                    day=day,
                    hour=start_hour,
                    room_type=room["room_type"],
                    is_exam_week=int(is_exam_week),
                    historical_load=round(load, 2)
                )
                
                status = "⚠️ Predicted Busy" if pred == 1 else "✅ Predicted Quiet"
                icon = "🔴" if pred == 1 else "🟢"
                
                st.markdown(f"### {icon} **{room['room_name']}**")
                st.info(f"📍 Type: `{room['room_type']}` | 🪑 Capacity: `{room['capacity']}`")
                st.info(f"🔮 {status} (Confidence: `{conf*100:.0f}%`)")
                st.divider()
        else:
            st.warning("⚠️ No rooms match your exact request right now.")
            
        # Display Rejection Reasons
        if rejected_reasons:
            st.subheader("🚫 Why Other Rooms Were Rejected")
            for r in rejected_reasons:
                st.warning(r)
        else:
            st.info("️ All rooms were either valid or matched your request perfectly.")