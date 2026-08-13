import streamlit as st
import folium

from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation


st.set_page_config(
    page_title="Location Selection Test",
    page_icon="📍",
    layout="wide"
)


st.title("📍 Select Complaint Location")


st.write(
    "Choose the location where the complaint actually occurred."
)


# ------------------------------------------------
# CURRENT LOCATION
# ------------------------------------------------

st.subheader("1️⃣ Use Current Location")

location = streamlit_geolocation()


latitude = None
longitude = None


if location:

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if latitude is not None and longitude is not None:

        st.success("✅ Current location detected!")

        st.write(
            f"Latitude: `{latitude}`"
        )

        st.write(
            f"Longitude: `{longitude}`"
        )

        if location.get("accuracy"):

            st.write(
                f"Accuracy: ±{location['accuracy']:.2f} meters"
            )


# ------------------------------------------------
# MAP
# ------------------------------------------------

st.divider()

st.subheader("2️⃣ Select Location on Map")

st.write(
    "Click anywhere on the map to select the exact "
    "complaint location."
)


# Default location
default_lat = 12.9716
default_lon = 77.5946


# Use GPS location if available
if latitude is not None and longitude is not None:

    default_lat = latitude
    default_lon = longitude


m = folium.Map(
    location=[
        default_lat,
        default_lon
    ],
    zoom_start=14
)


# Add GPS marker
if latitude is not None and longitude is not None:

    folium.Marker(
        [
            latitude,
            longitude
        ],
        popup="Current Location",
        tooltip="Current Location"
    ).add_to(m)


# Display map
map_data = st_folium(
    m,
    width=None,
    height=500
)


# ------------------------------------------------
# MAP CLICK
# ------------------------------------------------

if map_data:

    clicked = map_data.get("last_clicked")

    if clicked:

        selected_lat = clicked["lat"]
        selected_lon = clicked["lng"]

        st.success(
            "📌 Location selected successfully!"
        )

        st.write(
            f"**Latitude:** {selected_lat:.6f}"
        )

        st.write(
            f"**Longitude:** {selected_lon:.6f}"
        )

        st.info(
            "This location will be used for your complaint."
        )