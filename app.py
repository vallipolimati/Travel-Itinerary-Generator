import streamlit as st
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
import time

# Configure API key (replace with your actual key from Google Cloud Console)
api_key = "AIzaSyDoNIGR9wNJ9jbM05WMbBTfuVQxEnU5faA"
genai.configure(api_key=api_key)

# Function to generate itinerary with quota handling
@st.cache_data
def generate_itinerary(destination, days, nights):
    model = genai.GenerativeModel("gemini-2.0-flash")  # ✅ valid model
    prompt = f"Create a detailed travel itinerary for {days} days and {nights} nights in {destination}."

    try:
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.4,
                "top_p": 0.95,
                "top_k": 64,
                "max_output_tokens": 1024,  # ✅ reduced to save quota
            },
        )
        return response.text

    except ResourceExhausted as e:
        # Handle quota exceeded error gracefully
        wait_time = getattr(e, "retry_delay", None)
        delay = wait_time.seconds if wait_time else 20
        st.warning(f"⚠️ Free quota exceeded. Retrying in {delay} seconds...")
        time.sleep(delay)

        # Retry once
        try:
            response = model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.4,
                    "top_p": 0.95,
                    "top_k": 64,
                    "max_output_tokens": 1024,
                },
            )
            return response.text
        except ResourceExhausted:
            return "❌ Daily free quota exhausted. Please wait until tomorrow or use a new API key."

    except Exception as e:
        return f"❌ Error: {e}"

# Streamlit UI
st.title("✈️ Travel Itinerary Generator")

destination = st.text_input("Enter your desired destination:")
days = st.number_input("Enter the number of days:", min_value=1)
nights = st.number_input("Enter the number of nights:", min_value=0)

if st.button("Generate Itinerary"):
    if destination.strip():
        itinerary = generate_itinerary(destination, days, nights)
        st.markdown("### Generated Itinerary")
        st.text_area("Generated Itinerary:", value=itinerary, height=300)
    else:
        st.error("Please make sure all inputs are provided and valid.")