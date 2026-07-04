import streamlit as st
import requests
import os
import pandas as pd

# --- Helper functions ---
def check_health(base_url: str):
    """Checks the health of the backend API."""
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            return True, response.json()
    except requests.exceptions.RequestException:
        pass
    return False, None

def call_predict_api(payload: dict, base_url: str):
    """Calls the backend prediction API."""
    try:
        response = requests.post(f"{base_url}/predict", json=payload, timeout=10)
        return response
    except requests.exceptions.RequestException as e:
        return {"error": "ConnectionError", "details": str(e)}

# --- App Configuration ---
st.set_page_config(
    page_title="Insurance Premium Predictor",
    page_icon="🛡️",
    layout="wide"
)

# --- Sidebar ---
st.sidebar.title("Configuration")
default_api_url = os.environ.get("API_BASE_URL", "http://13.60.245.74:8000")
api_base_url = st.sidebar.text_input("API Base URL", value=default_api_url)

# Health Check
st.sidebar.subheader("Backend Status")
is_online, health_data = check_health(api_base_url)
if is_online:
    st.sidebar.success("🟢 Online")
else:
    st.sidebar.error("🔴 Offline")

# --- Main App ---
st.title("🛡️ Insurance Premium Predictor")
st.markdown(
    """
    This application predicts your **Insurance Premium Category** (Low, Medium, or High) 
    based on your profile. Please fill in the details below and click **Predict Premium Category**.
    """
)

# Form Layout
if "prediction_result" not in st.session_state:
    st.session_state.prediction_result = None

with st.form("prediction_form"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        age = st.number_input("Age", min_value=0, max_value=120, value=30, step=1, help="Age of the individual")
        weight = st.number_input("Weight (kg)", min_value=0.0, max_value=500.0, value=70.0, step=0.1, help="Weight in kg")
        height = st.number_input("Height (cm)", min_value=0.0, max_value=300.0, value=170.0, step=0.1, help="Height in cm")
        
    with col2:
        income_lpa = st.number_input("Annual Income (LPA)", min_value=0.0, max_value=1000.0, value=5.0, step=0.1, help="Annual income in Lakhs Per Annum")
        smoker = st.radio("Smoker", options=["Yes", "No"], index=1, help="Whether the individual smokes")
        
    with col3:
        city = st.text_input("City", placeholder="e.g. Mumbai", help="City of residence")
        
        occupation_mapping = {
            "Government Job": "government_job",
            "Business Owner": "business_owner",
            "Private Job": "private_job",
            "Freelancer": "freelancer",
            "Retired": "retired",
            "Student": "student",
            "Unemployed": "unemployed"
        }
        occupation_display = st.selectbox("Occupation", options=list(occupation_mapping.keys()), help="Current occupation")

    col_btn1, col_btn2 = st.columns([1, 5])
    with col_btn1:
        submit = st.form_submit_button("Predict Premium Category")
    with col_btn2:
        reset = st.form_submit_button("Reset", type="secondary")

# Handle Reset
if reset:
    st.session_state.prediction_result = None
    st.rerun()

# Handle Submit
if submit:
    if not city.strip():
        st.error("Please enter a valid city.")
    else:
        payload = {
            "age": int(age),
            "weight": float(weight),
            "height": float(height),
            "income_lpa": float(income_lpa),
            "smoker": True if smoker == "Yes" else False,
            "city": city.strip(),
            "occupation": occupation_mapping[occupation_display]
        }
        
        with st.spinner("Calling Prediction API..."):
            response = call_predict_api(payload, api_base_url)
            
            if isinstance(response, dict) and response.get("error") == "ConnectionError":
                st.error(f"Failed to connect to the backend API. Please check if the backend is running and the API base URL is correct.\n\nDetails: {response.get('details')}")
                st.session_state.prediction_result = None
            elif response.status_code == 200:
                st.session_state.prediction_result = response.json()
            elif response.status_code == 422:
                # Validation error
                error_data = response.json()
                details = error_data.get("detail", [])
                st.session_state.prediction_result = None
                
                st.error("Validation failed. Please correct the following errors:")
                for err in details:
                    # e.g., ['body', 'age'] -> 'body -> age'
                    loc = " -> ".join(map(str, err.get("loc", [])))
                    msg = err.get("msg", "")
                    st.error(f"**{loc}**: {msg}")
            else:
                st.error(f"Unexpected error (Status Code: {response.status_code})")
                try:
                    st.json(response.json())
                except:
                    st.text(response.text)
                st.session_state.prediction_result = None

# Display Results
if st.session_state.get("prediction_result"):
    result = st.session_state.prediction_result
    st.divider()
    st.subheader("Prediction Results")
    
    prediction_data = result.get("prediction", result) if isinstance(result.get("prediction"), dict) else result
    
    cat = prediction_data.get("predicted_category", "Unknown")
    conf = prediction_data.get("confidence", 0.0)
    probs = prediction_data.get("class_probabilities", {})
    
    col_res1, col_res2 = st.columns(2)
    
    with col_res1:
        # Determine color
        color = "green"
        if cat.lower() == "high":
            color = "red"
        elif cat.lower() == "medium":
            color = "orange"
            
        st.markdown(f"### Predicted Category: <span style='color:{color}; font-weight:bold;'>{cat}</span>", unsafe_allow_html=True)
        st.metric("Confidence", f"{conf * 100:.2f}%")
        
    with col_res2:
        st.write("**Class Probabilities**")
        if probs:
            # Sort by value descending
            sorted_probs = dict(sorted(probs.items(), key=lambda item: item[1], reverse=True))
            df_probs = pd.DataFrame(list(sorted_probs.items()), columns=["Category", "Probability"])
            df_probs.set_index("Category", inplace=True)
            
            # Since probabilities are between 0 and 1, multiply by 100 for percentages in the chart
            df_probs["Probability (%)"] = df_probs["Probability"] * 100
            st.bar_chart(df_probs["Probability (%)"])
            
    with st.expander("Show raw API response"):
        st.json(result)
