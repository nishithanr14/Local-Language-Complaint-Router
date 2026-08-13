import streamlit as st
from streamlit_geolocation import streamlit_geolocation

st.set_page_config(
    page_title="Location Test",
    page_icon="📍"
)

st.title("📍 Location Test")

st.write(
    "Click the button below and allow location access."
)

location = streamlit_geolocation()

if location:

    latitude = location.get("latitude")
    longitude = location.get("longitude")
    accuracy = location.get("accuracy")

    if latitude is not None and longitude is not None:

        st.success("✅ Location detected!")

        st.write(f"**Latitude:** {latitude}")
        st.write(f"**Longitude:** {longitude}")

        if accuracy:
            st.write(
                f"**Accuracy:** ±{accuracy:.2f} meters"
            )

    else:

        st.warning(
            "Location has not been detected yet. "
            "Please allow location access."
        )