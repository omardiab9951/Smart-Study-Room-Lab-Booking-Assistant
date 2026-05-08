# 🎓 Smart Study Room & Lab Booking Assistant

> **Tagline:** Help students find the best room at the right time.  
> **Course:** CET251 - Artificial Intelligence | El Sewedy University of Technology

## 📖 Overview
Manual room booking is slow, error-prone, and often leads to double bookings. This project automates the process by acting as an AI-powered "university secretary." It instantly checks room availability, enforces capacity and equipment rules, prevents scheduling conflicts using a Constraint Satisfaction Problem (CSP) solver, and predicts crowd levels using a trained Neural Network.

## ✨ Key Features
- 🔒 **CSP Solver:** Finds valid rooms while strictly enforcing capacity, equipment, and no-overlap constraints.
- ⏰ **Working Hours Logic:** Enforces a 9:00 AM – 6:00 PM booking window with dynamic duration limits to prevent late checkouts.
-  **AI Demand Predictor:** A Multi-Layer Perceptron (MLP) neural network forecasts "Busy" vs "Quiet" periods based on historical booking patterns.
- 🖥️ **Streamlit UI:** Clean, responsive web interface with a custom dark-purple theme.
-  **Transparent Feedback:** Clearly displays valid rooms, AI confidence scores, and exact reasons why other rooms were rejected.

## 🛠️ Tech Stack
- **Python 3.11+**
- **Pandas** (Data manipulation & Excel handling)
- **Scikit-Learn** (Neural Network & Feature Scaling)
- **Streamlit** (Web interface)
- **Joblib** (Model serialization)

##  Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt

2. Run the Application

```bash
streamlit run src/app.py
```

The app will automatically open in your browser at `http://localhost:8501`.

## 📁 Project Structure

```
SmartStudyRoom/
├── data/                  # University room & booking datasets
│   ├── rooms.xlsx
│   └── bookings.csv.xlsx
├── models/                # Trained AI artifacts
│   ├── demand_predictor.pkl
│   ├── day_encoder.pkl
│   ├── room_type_encoder.pkl
│   └── feature_scaler.pkl
├── src/                   # Core application logic
│   ├── app.py             # Streamlit UI & integration
│   ├── constraints.py     # Rule validation engine
│   ├── solver.py          # CSP booking solver
│   ├── predictor.py       # Neural network interface
│   └── train_predictor.py # Model training script
└── requirements.txt       # Python dependencies
```

## 🧠 How It Works

1. **Input:** Student enters group size, preferred day, time, duration, and required features.
2. **Validate:** `constraints.py` checks working hours (9 AM–6 PM), capacity, equipment, and schedule overlaps.
3. **Solve:** `solver.py` filters rooms using CSP logic and returns valid options.
4. **Predict:** `predictor.py` loads the trained MLP model to forecast building crowd levels.
5. **Display:** Streamlit shows available rooms, AI predictions with confidence scores, and clear rejection reasons.

## 📄 License

Academic project for CET251. Free for educational and research use.
