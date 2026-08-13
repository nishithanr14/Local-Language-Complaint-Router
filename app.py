import streamlit as st
import joblib
import pandas as pd
import plotly.express as px
import folium

from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation
from geopy.geocoders import Nominatim

# ============================================================
# CONTACT IMPORTS
# ============================================================

from data.department_contacts import department_contacts
from data.mescom_contacts import mescom_contacts

from data.udupi_contacts import (
    udupi_contacts,
    udupi_district_fallback
)

from data.mysuru_contacts import (
    cescom_contacts,
    mysuru_local_administration,
    mysuru_traffic_contact,
    mysuru_city_corporation,
    mysuru_district_fallback
)

from data.karnataka_district_contacts import (
    get_district_contact
)

# ============================================================
# DATABASE
# ============================================================

from utils.database import (
    create_table,
    insert_complaint,
    get_complaints
)

# ============================================================
# AUTHENTICATION
# ============================================================

from auth import (
    login,
    register,
    forgot_password,
    check_login,
    logout
)


# ============================================================
# PAGE SETTINGS
# ============================================================

st.set_page_config(
    page_title="Local Complaint Router",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM UI
# ============================================================

st.markdown(
    """
    <style>

    /* =====================================================
       HIDE STREAMLIT AUTOMATIC PAGE NAVIGATION
       ===================================================== */

    [data-testid="stSidebarNav"] {
        display: none;
    }

    /* =====================================================
       MAIN CONTENT WIDTH
       ===================================================== */

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 2rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }

    /* =====================================================
       HEADINGS
       ===================================================== */

    h1 {
        font-size: 2.5rem !important;
    }

    h2 {
        font-size: 2rem !important;
    }

    h3 {
        font-size: 1.5rem !important;
    }

    /* =====================================================
       BUTTONS
       ===================================================== */

    .stButton > button {
        font-size: 1rem;
        padding: 0.6rem 1.2rem;
        min-height: 45px;
    }

    /* =====================================================
       TEXT AREA
       ===================================================== */

    textarea {
        font-size: 1rem !important;
    }

    /* =====================================================
       METRICS
       ===================================================== */

    [data-testid="stMetricValue"] {
        font-size: 1.7rem;
    }

    /* =====================================================
       ALERTS
       ===================================================== */

    .stAlert {
        font-size: 1rem;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

create_table()


# ============================================================
# LOAD ML MODEL
# ============================================================

model = joblib.load(
    "model/classifier.pkl"
)

vectorizer = joblib.load(
    "model/vectorizer.pkl"
)


# ============================================================
# TALUK NAME NORMALIZATION
# ============================================================

def normalize_taluk_name(taluk):

    if not taluk:
        return ""

    # Remove Taluk variations
    taluk = (
        str(taluk)
        .strip()
        .lower()
        .replace(" taluk", "")
        .replace("taluk", "")
        .strip()
    )

    taluk_aliases = {

        # ====================================================
        # DAKSHINA KANNADA
        # ====================================================

        "mangalore": "Mangaluru",
        "mangaluru": "Mangaluru",

        "beltangadi": "Belthangady",
        "belthangadi": "Belthangady",
        "belthangady": "Belthangady",

        "moodbidri": "Moodabidri",
        "moodabidri": "Moodabidri",

        "ullal": "Ullala",
        "ullala": "Ullala",

        "bantwal": "Bantwal",

        "puttur": "Puttur",

        "sullia": "Sullia",

        "kadaba": "Kadaba",

        "mulki": "Mulki",

        # ====================================================
        # UDUPI
        # ====================================================

        "udupi": "Udupi",

        "kundapura": "Kundapura",

        "karkala": "Karkala",

        "brahmavara": "Brahmavar",
        "brahmavar": "Brahmavar",

        # ====================================================
        # MYSURU
        # ====================================================

        "mysore": "Mysuru",
        "mysuru": "Mysuru",

        "nanjangud": "Nanjangud",

        "t. narasipura": "T.Narasipura",
        "t.narasipura": "T.Narasipura",
        "t narasipura": "T.Narasipura",

        "hunsur": "Hunsur",

        "k.r. nagara": "K.R.Nagara",
        "k.r.nagara": "K.R.Nagara",
        "kr nagara": "K.R.Nagara",
        "krnagara": "K.R.Nagara",

        "h.d. kote": "H.D.Kote",
        "h.d.kote": "H.D.Kote",
        "hd kote": "H.D.Kote",
        "hdkote": "H.D.Kote",

        "periyapatna": "Periyapatna",

        "sargur": "Sargur",

        "saligrama": "Saligrama"
    }

    return taluk_aliases.get(
        taluk,
        taluk.title()
    )


# ============================================================
# DISTRICT NAME NORMALIZATION
# ============================================================

def normalize_district_name(district):

    if not district:
        return ""

    district = (
        str(district)
        .strip()
        .lower()
    )

    district_aliases = {

        "dakshina kannada": "Dakshina Kannada",
        "dakshina kannada district": "Dakshina Kannada",

        "udupi": "Udupi",
        "udupi district": "Udupi",

        "mysuru": "Mysuru",
        "mysore": "Mysuru",
        "mysuru district": "Mysuru",
        "mysore district": "Mysuru",

        "bagalkot": "Bagalkote",
        "bagalkote": "Bagalkote",

        "bangalore urban": "Bengaluru Urban",
        "bengaluru urban": "Bengaluru Urban",

        "bangalore rural": "Bengaluru Rural",
        "bengaluru rural": "Bengaluru Rural",

        "belgaum": "Belagavi",
        "belagavi": "Belagavi",

        "bellary": "Ballari",
        "ballari": "Ballari",

        "bijapur": "Vijayapura",
        "vijayapura": "Vijayapura",

        "gulbarga": "Kalaburagi",
        "kalaburagi": "Kalaburagi",

        "shimoga": "Shivamogga",
        "shivamogga": "Shivamogga",

        "tumkur": "Tumakuru",
        "tumakuru": "Tumakuru",

        "chikmagalur": "Chikkamagaluru",
        "chikkamagaluru": "Chikkamagaluru",

        "chitradurga": "Chitradurga",

        "hassan": "Hassan",

        "kodagu": "Kodagu",

        "kolar": "Kolar",

        "mandya": "Mandya",

        "raichur": "Raichur",

        "yadgir": "Yadgir",

        "haveri": "Haveri",

        "dharwad": "Dharwad",

        "uttara kannada": "Uttara Kannada",

        "dakshina kannada": "Dakshina Kannada",

        "vijayanagara": "Vijayanagara",

        "chamarajanagar": "Chamarajanagar",

        "chikkaballapur": "Chikkaballapur",

        "ramanagara": "Ramanagara"
    }

    return district_aliases.get(
        district,
        str(district).title()
    )


# ============================================================
# LOCATION FUNCTION
# ============================================================

def get_location_details(latitude, longitude):

    geolocator = Nominatim(
        user_agent="local_language_complaint_router"
    )

    try:

        location = geolocator.reverse(
            (latitude, longitude),
            language="en",
            zoom=18,
            addressdetails=True
        )

        if location:

            address = location.raw.get(
                "address",
                {}
            )

            city = (
                address.get("city")
                or address.get("town")
                or address.get("municipality")
                or address.get("village")
                or address.get("suburb")
                or ""
            )

            district = (
                address.get("state_district")
                or address.get("district")
                or ""
            )

            taluk = (
                address.get("county")
                or address.get("taluk")
                or ""
            )

            return {
                "address": location.address,
                "city": city,
                "district": district,
                "taluk": taluk
            }

    except Exception as e:

        print(
            f"Reverse geocoding error: {e}"
        )

    return None


# ============================================================
# LOGIN SYSTEM
# ============================================================

if not check_login():

    st.sidebar.title(
        "🔐 Account"
    )

    option = st.sidebar.radio(
        "Choose option",
        [
            "Login",
            "Register",
            "Forgot Password"
        ]
    )

    if option == "Login":

        login()

    elif option == "Register":

        register()

    else:

        forgot_password()

    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title(
    "🏛️ Complaint Router"
)


if "username" in st.session_state:

    st.sidebar.success(
        f"Welcome, {st.session_state['username']}"
    )


# ============================================================
# CUSTOM NAVIGATION
# ============================================================

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 App",
        "📊 Dashboard",
        "📋 History"
    ]
)


# ============================================================
# LOGOUT
# ============================================================

if st.sidebar.button("Logout"):

    logout()

    st.rerun()


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

if "selected_latitude" not in st.session_state:
    st.session_state["selected_latitude"] = None

if "selected_longitude" not in st.session_state:
    st.session_state["selected_longitude"] = None

if "location_accuracy" not in st.session_state:
    st.session_state["location_accuracy"] = None

if "location_selected" not in st.session_state:
    st.session_state["location_selected"] = False

if "prediction_done" not in st.session_state:
    st.session_state["prediction_done"] = False

if "predicted_department" not in st.session_state:
    st.session_state["predicted_department"] = None

if "prediction_confidence" not in st.session_state:
    st.session_state["prediction_confidence"] = 0

if "saved_complaint" not in st.session_state:
    st.session_state["saved_complaint"] = ""

if "saved_address" not in st.session_state:
    st.session_state["saved_address"] = ""

if "saved_city" not in st.session_state:
    st.session_state["saved_city"] = ""

if "saved_district" not in st.session_state:
    st.session_state["saved_district"] = ""

if "saved_taluk" not in st.session_state:
    st.session_state["saved_taluk"] = ""

if "complaint_saved" not in st.session_state:
    st.session_state["complaint_saved"] = False


# ============================================================
# MAIN APP
# ============================================================

if menu == "🏠 App":

    st.title(
        "🏛️ Local Language Complaint Router"
    )

    st.write(
        """
        Enter your complaint in English, Kannada,
        or mixed language. AI will route it to the
        correct department.
        """
    )

    st.divider()


    # ========================================================
    # LOCATION SECTION
    # ========================================================

    st.header(
        "📍 Step 1: Select Complaint Location"
    )

    st.info(
        """
        Select the location where the complaint actually
        occurred. You can use your current GPS location
        or manually select another location on the map.
        """
    )


    # ========================================================
    # CURRENT LOCATION
    # ========================================================

    st.subheader(
        "📍 Option 1: Use My Current Location"
    )

    current_location = streamlit_geolocation()

    current_latitude = None
    current_longitude = None
    current_accuracy = None

    if current_location:

        current_latitude = current_location.get(
            "latitude"
        )

        current_longitude = current_location.get(
            "longitude"
        )

        current_accuracy = current_location.get(
            "accuracy"
        )


    if (
        current_latitude is not None
        and current_longitude is not None
    ):

        st.success(
            "✅ Current location detected!"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.write(
                f"**Latitude:** "
                f"{current_latitude:.6f}"
            )

        with col2:

            st.write(
                f"**Longitude:** "
                f"{current_longitude:.6f}"
            )

        with col3:

            if current_accuracy is not None:

                st.write(
                    f"**Accuracy:** "
                    f"±{current_accuracy:.2f} m"
                )

            else:

                st.write(
                    "**Accuracy:** Not available"
                )


        if st.button(
            "📌 Use This Current Location"
        ):

            st.session_state[
                "selected_latitude"
            ] = current_latitude

            st.session_state[
                "selected_longitude"
            ] = current_longitude

            st.session_state[
                "location_accuracy"
            ] = current_accuracy

            st.session_state[
                "location_selected"
            ] = True

            st.session_state[
                "prediction_done"
            ] = False

            st.rerun()


    # ========================================================
    # MAP
    # ========================================================

    st.divider()

    st.subheader(
        "🗺️ Option 2: Select Location on Map"
    )

    st.write(
        """
        Click anywhere on the map to select the exact
        location where the complaint occurred.
        """
    )

    default_latitude = 12.9716
    default_longitude = 77.5946


    if (
        current_latitude is not None
        and current_longitude is not None
    ):

        default_latitude = current_latitude
        default_longitude = current_longitude


    if (
        st.session_state[
            "selected_latitude"
        ] is not None
    ):

        default_latitude = st.session_state[
            "selected_latitude"
        ]

        default_longitude = st.session_state[
            "selected_longitude"
        ]


    # ========================================================
    # CREATE MAP
    # ========================================================

    map_object = folium.Map(
        location=[
            default_latitude,
            default_longitude
        ],
        zoom_start=13,
        control_scale=True
    )


    # ========================================================
    # CURRENT LOCATION MARKER
    # ========================================================

    if (
        current_latitude is not None
        and current_longitude is not None
    ):

        folium.Marker(
            [
                current_latitude,
                current_longitude
            ],
            popup="Your Current Location",
            tooltip="Current Location"
        ).add_to(map_object)


    # ========================================================
    # SELECTED LOCATION MARKER
    # ========================================================

    if (
        st.session_state[
            "selected_latitude"
        ] is not None
    ):

        folium.Marker(
            [
                st.session_state[
                    "selected_latitude"
                ],
                st.session_state[
                    "selected_longitude"
                ]
            ],
            popup="Selected Complaint Location",
            tooltip="Complaint Location",
            icon=folium.Icon(
                color="red"
            )
        ).add_to(map_object)


    # ========================================================
    # DISPLAY MAP
    # ========================================================

    map_data = st_folium(
        map_object,
        width=1400,
        height=650,
        key="complaint_location_map"
    )


    # ========================================================
    # HANDLE MAP CLICK
    # ========================================================

    if map_data:

        clicked_location = map_data.get(
            "last_clicked"
        )

        if clicked_location:

            new_latitude = clicked_location["lat"]
            new_longitude = clicked_location["lng"]

            if (
                st.session_state[
                    "selected_latitude"
                ] != new_latitude

                or

                st.session_state[
                    "selected_longitude"
                ] != new_longitude
            ):

                st.session_state[
                    "selected_latitude"
                ] = new_latitude

                st.session_state[
                    "selected_longitude"
                ] = new_longitude

                st.session_state[
                    "location_accuracy"
                ] = None

                st.session_state[
                    "location_selected"
                ] = True

                st.session_state[
                    "prediction_done"
                ] = False

                st.rerun()


    # ========================================================
    # GET SELECTED LOCATION
    # ========================================================

    latitude = st.session_state.get(
        "selected_latitude"
    )

    longitude = st.session_state.get(
        "selected_longitude"
    )

    accuracy = st.session_state.get(
        "location_accuracy"
    )


    # ========================================================
    # LOCATION DETAILS
    # ========================================================

    location_details = None


    if (
        latitude is not None
        and longitude is not None
    ):

        st.success(
            "📍 Location selected successfully!"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Latitude",
                f"{latitude:.6f}"
            )

        with col2:

            st.metric(
                "Longitude",
                f"{longitude:.6f}"
            )

        with col3:

            if accuracy is not None:

                st.metric(
                    "GPS Accuracy",
                    f"{accuracy:.1f} m"
                )

            else:

                st.metric(
                    "Location Type",
                    "Manual"
                )


        # ====================================================
        # REVERSE GEOCODING
        # ====================================================

        with st.spinner(
            "📍 Finding exact address..."
        ):

            location_details = get_location_details(
                latitude,
                longitude
            )


        # ====================================================
        # DISPLAY ADDRESS
        # ====================================================

        if location_details:

            st.subheader(
                "🏠 Selected Address"
            )

            st.info(
                f"📍 {location_details['address']}"
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.write(
                    f"🏙️ **City/Town:** "
                    f"{location_details['city']}"
                )

            with col2:

                st.write(
                    f"📌 **District:** "
                    f"{location_details['district']}"
                )

            with col3:

                st.write(
                    f"📌 **Taluk:** "
                    f"{location_details['taluk']}"
                )

        else:

            st.warning(
                "⚠️ Exact address could not be determined."
            )

    else:

        st.warning(
            "📍 Please select a location before "
            "entering your complaint."
        )


    # ========================================================
    # COMPLAINT SECTION
    # ========================================================

    st.divider()

    st.header(
        "📝 Step 2: Enter Your Complaint"
    )

    complaint = st.text_area(
        "Enter your complaint:",
        placeholder=(
            "Example: Water supply illa "
            "from yesterday..."
        ),
        height=150
    )


    # ========================================================
    # PREDICTION BUTTON
    # ========================================================

    if st.button(
        "🤖 Predict Department",
        type="primary"
    ):

        if (
            latitude is None
            or longitude is None
        ):

            st.warning(
                "📍 Please select your complaint "
                "location first."
            )

        elif complaint.strip() == "":

            st.warning(
                "Please enter your complaint."
            )

        elif len(
            complaint.strip()
        ) < 5:

            st.warning(
                "Please enter a more detailed complaint."
            )

        elif complaint.strip().isdigit():

            st.warning(
                "Please enter a text complaint."
            )

        else:

            # =================================================
            # ML PREDICTION
            # =================================================

            complaint_vector = vectorizer.transform(
                [complaint]
            )

            prediction = model.predict(
                complaint_vector
            )

            department = prediction[0]

            confidence = 0

            if hasattr(
                model,
                "predict_proba"
            ):

                probability = model.predict_proba(
                    complaint_vector
                )

                confidence = max(
                    probability[0]
                ) * 100


            # =================================================
            # SAVE PREDICTION TO SESSION
            # =================================================

            st.session_state[
                "prediction_done"
            ] = True

            st.session_state[
                "predicted_department"
            ] = department

            st.session_state[
                "prediction_confidence"
            ] = confidence

            st.session_state[
                "saved_complaint"
            ] = complaint


            # =================================================
            # SAVE LOCATION DETAILS
            # =================================================

            if location_details:

                st.session_state[
                    "saved_address"
                ] = location_details["address"]

                st.session_state[
                    "saved_city"
                ] = location_details["city"]

                st.session_state[
                    "saved_district"
                ] = location_details["district"]

                st.session_state[
                    "saved_taluk"
                ] = location_details["taluk"]

            else:

                st.session_state[
                    "saved_address"
                ] = ""

                st.session_state[
                    "saved_city"
                ] = ""

                st.session_state[
                    "saved_district"
                ] = ""

                st.session_state[
                    "saved_taluk"
                ] = ""


            # =================================================
            # SAVE COMPLAINT TO DATABASE
            # =================================================

            address = st.session_state[
                "saved_address"
            ]

            landmark = st.session_state[
                "saved_city"
            ]

            insert_complaint(
                complaint,
                department,
                confidence,
                latitude,
                longitude,
                accuracy,
                address,
                landmark
            )

            st.session_state[
                "complaint_saved"
            ] = True


    # ========================================================
    # DISPLAY STORED PREDICTION
    # ========================================================

    if st.session_state[
        "prediction_done"
    ]:

        department = st.session_state[
            "predicted_department"
        ]

        confidence = st.session_state[
            "prediction_confidence"
        ]

        saved_address = st.session_state[
            "saved_address"
        ]

        saved_city = st.session_state[
            "saved_city"
        ]

        saved_district = st.session_state[
            "saved_district"
        ]

        saved_taluk = st.session_state[
            "saved_taluk"
        ]


        st.divider()

        st.header(
            "🤖 AI Prediction Result"
        )

        st.success(
            f"🏢 Department: {department}"
        )

        st.info(
            f"🤖 AI Confidence: "
            f"{confidence:.2f}%"
        )


        # ====================================================
        # LOW CONFIDENCE
        # ====================================================

        if confidence < 40:

            st.warning(
                "⚠️ AI confidence is low. "
                "Please provide more details."
            )


        # ====================================================
        # CONTACT INFORMATION
        # ====================================================

        st.subheader(
            "📞 Contact Information"
        )


        # ====================================================
        # NORMALIZE TALUK
        # ====================================================

        selected_taluk = normalize_taluk_name(
            saved_taluk
        )


        # ====================================================
        # NORMALIZE DISTRICT
        # ====================================================

        selected_district = normalize_district_name(
            saved_district
        )


        # ====================================================
        # UDUPI DISTRICT
        # ====================================================

        if selected_district == "Udupi":

            if selected_taluk in udupi_contacts:

                taluk_contacts = udupi_contacts[
                    selected_taluk
                ]

                if department in taluk_contacts:

                    contact = taluk_contacts[
                        department
                    ]

                    st.success(
                        f"🏢 {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                elif (
                    "Local Administration"
                    in taluk_contacts
                ):

                    contact = taluk_contacts[
                        "Local Administration"
                    ]

                    st.success(
                        f"🏢 {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                    st.caption(
                        "ℹ️ Department-specific "
                        "contact is not available. "
                        "Showing the verified local "
                        "administration contact."
                    )

                else:

                    st.info(
                        f"📞 "
                        f"{udupi_district_fallback['department']}: "
                        f"{udupi_district_fallback['phone']}"
                    )

            else:

                st.warning(
                    f"⚠️ Taluk contact for "
                    f"'{selected_taluk}' "
                    f"is not available."
                )

                st.info(
                    f"📞 "
                    f"{udupi_district_fallback['department']}: "
                    f"{udupi_district_fallback['phone']}"
                )


        # ====================================================
        # DAKSHINA KANNADA
        # ====================================================

        elif selected_district == "Dakshina Kannada":

            # =================================================
            # ELECTRICITY → MESCOM
            # =================================================

            if department == "Electricity":

                if selected_taluk in mescom_contacts:

                    contact = mescom_contacts[
                        selected_taluk
                    ]

                    st.success(
                        f"⚡ {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                else:

                    st.warning(
                        f"⚠️ MESCOM contact "
                        f"for '{selected_taluk}' "
                        f"is not available."
                    )


            # =================================================
            # OTHER DEPARTMENTS
            # =================================================

            elif selected_taluk in department_contacts:

                taluk_contacts = department_contacts[
                    selected_taluk
                ]

                if department in taluk_contacts:

                    contact = taluk_contacts[
                        department
                    ]

                    st.success(
                        f"🏢 {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                elif (
                    "Local Administration"
                    in taluk_contacts
                ):

                    contact = taluk_contacts[
                        "Local Administration"
                    ]

                    st.success(
                        f"🏢 {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                    st.caption(
                        "ℹ️ Department-specific "
                        "contact is not available. "
                        "Showing the verified local "
                        "administration contact."
                    )

                else:

                    st.warning(
                        f"⚠️ Contact for "
                        f"{department} "
                        f"in {selected_taluk} "
                        f"is not available."
                    )

            else:

                st.warning(
                    f"⚠️ Contact information "
                    f"for '{selected_taluk}' "
                    f"is not available."
                )


        # ====================================================
        # MYSURU DISTRICT
        # ====================================================

        elif selected_district == "Mysuru":

            # =================================================
            # ELECTRICITY → CESCOM
            # =================================================

            if department == "Electricity":

                if selected_taluk in cescom_contacts:

                    contact = cescom_contacts[
                        selected_taluk
                    ]

                    st.success(
                        f"⚡ {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                else:

                    st.info(
                        f"⚡ "
                        f"{mysuru_district_fallback['department']}"
                    )

                    st.info(
                        f"📞 "
                        f"{mysuru_district_fallback['phone']}"
                    )


            # =================================================
            # TRAFFIC
            # =================================================

            elif department == "Traffic":

                st.success(
                    f"🚦 "
                    f"{mysuru_traffic_contact['department']}"
                )

                st.info(
                    f"📞 "
                    f"{mysuru_traffic_contact['phone']}"
                )

                st.caption(
                    "ℹ️ Verified Mysuru Traffic Police "
                    "contact. This is used as the district/"
                    "city traffic contact rather than "
                    "inventing separate taluk numbers."
                )


            # =================================================
            # MUNICIPAL / SANITATION
            # =================================================

            elif department in [
                "Sanitation",
                "Municipality",
                "Roads",
                "Water Supply"
            ] and (
                selected_taluk == "Mysuru"
                or "mysuru" in saved_city.lower()
                or "mysore" in saved_city.lower()
            ):

                st.success(
                    f"🏛️ "
                    f"{mysuru_city_corporation['department']}"
                )

                st.info(
                    f"📞 "
                    f"{mysuru_city_corporation['phone']}"
                )

                st.caption(
                    "ℹ️ Mysuru City Corporation contact "
                    "is primarily applicable to Mysuru city."
                )


            # =================================================
            # TALUK ADMINISTRATION
            # =================================================

            elif selected_taluk in mysuru_local_administration:

                contact = mysuru_local_administration[
                    selected_taluk
                ]

                if (
                    contact["phone"]
                    != "Not officially listed"
                ):

                    st.success(
                        f"🏢 {contact['department']}"
                    )

                    st.info(
                        f"📞 Contact: "
                        f"{contact['phone']}"
                    )

                    st.caption(
                        "ℹ️ Department-specific contact "
                        "is not available in the verified "
                        "Mysuru dataset. Showing the verified "
                        "taluk administration contact."
                    )

                else:

                    st.warning(
                        f"⚠️ No official phone number "
                        f"is listed for "
                        f"{contact['department']}."
                    )

                    st.info(
                        f"📞 "
                        f"{mysuru_district_fallback['department']}: "
                        f"{mysuru_district_fallback['phone']}"
                    )


            # =================================================
            # MYSURU FALLBACK
            # =================================================

            else:

                st.warning(
                    f"⚠️ Department-specific contact "
                    f"for '{department}' is not available "
                    f"for '{selected_taluk}'."
                )

                st.info(
                    f"📞 "
                    f"{mysuru_district_fallback['department']}: "
                    f"{mysuru_district_fallback['phone']}"
                )


        # ====================================================
        # ALL OTHER KARNATAKA DISTRICTS
        # ====================================================

        else:

            district_contact = get_district_contact(
                selected_district
            )

            if district_contact:

                st.success(
                    f"🏢 "
                    f"{district_contact['department']}"
                )

                st.info(
                    f"📞 Contact: "
                    f"{district_contact['phone']}"
                )

                st.caption(
                    "ℹ️ Department-specific contact "
                    "is not available in the current "
                    "database. Showing the verified "
                    "district administration contact."
                )

            else:

                st.warning(
                    f"⚠️ Verified contact information "
                    f"for '{selected_district}' "
                    f"is not available yet."
                )


        # ====================================================
        # COMPLAINT LOCATION
        # ====================================================

        st.subheader(
            "📍 Complaint Location"
        )

        st.write(
            f"**Latitude:** "
            f"{latitude:.6f}"
        )

        st.write(
            f"**Longitude:** "
            f"{longitude:.6f}"
        )


        if accuracy is not None:

            st.write(
                f"**GPS Accuracy:** "
                f"±{accuracy:.2f} meters"
            )

        else:

            st.write(
                "**Location Accuracy:** "
                "Manual map selection"
            )


        if saved_address:

            st.write(
                f"**Address:** "
                f"{saved_address}"
            )

        if saved_city:

            st.write(
                f"**City/Town:** "
                f"{saved_city}"
            )

        if saved_district:

            st.write(
                f"**District:** "
                f"{saved_district}"
            )

        if saved_taluk:

            st.write(
                f"**Taluk:** "
                f"{saved_taluk}"
            )


        # ====================================================
        # SAVE CONFIRMATION
        # ====================================================

        if st.session_state[
            "complaint_saved"
        ]:

            st.success(
                "✅ Complaint saved successfully!"
            )


# ============================================================
# DASHBOARD
# ============================================================

elif menu == "📊 Dashboard":

    st.title(
        "📊 AI Complaint Analytics Dashboard"
    )

    complaints = get_complaints()


    if not complaints:

        st.info(
            "No complaints available yet."
        )

    else:

        df = pd.DataFrame(
            complaints,
            columns=[
                "ID",
                "Complaint",
                "Department",
                "Confidence",
                "Date",
                "Latitude",
                "Longitude",
                "Accuracy",
                "Address",
                "Landmark"
            ]
        )


        # ====================================================
        # KPI
        # ====================================================

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "📋 Total Complaints",
                len(df)
            )

        with col2:

            st.metric(
                "🏢 Departments",
                df["Department"].nunique()
            )

        with col3:

            st.metric(
                "🤖 Average Confidence",
                f"{df['Confidence'].mean():.2f}%"
            )


        st.divider()


        # ====================================================
        # DEPARTMENT CHART
        # ====================================================

        st.subheader(
            "🏢 Department Wise Complaints"
        )

        department_count = (
            df["Department"]
            .value_counts()
            .reset_index()
        )

        department_count.columns = [
            "Department",
            "Count"
        ]

        bar_chart = px.bar(
            department_count,
            x="Department",
            y="Count",
            title="Complaint Distribution"
        )

        st.plotly_chart(
            bar_chart,
            use_container_width=True
        )


        # ====================================================
        # PIE CHART
        # ====================================================

        st.subheader(
            "📌 Complaint Distribution"
        )

        pie_chart = px.pie(
            department_count,
            names="Department",
            values="Count",
            title="Department Distribution"
        )

        st.plotly_chart(
            pie_chart,
            use_container_width=True
        )


        # ====================================================
        # CONFIDENCE
        # ====================================================

        st.subheader(
            "🤖 AI Confidence Analysis"
        )

        confidence_chart = px.line(
            df,
            x="ID",
            y="Confidence",
            markers=True,
            title="Prediction Confidence"
        )

        st.plotly_chart(
            confidence_chart,
            use_container_width=True
        )


        # ====================================================
        # RECENT COMPLAINTS
        # ====================================================

        st.subheader(
            "🕒 Recent Complaints"
        )

        st.dataframe(
            df.head(10),
            use_container_width=True
        )


# ============================================================
# HISTORY
# ============================================================

elif menu == "📋 History":

    st.title(
        "📋 Complaint History"
    )

    complaints = get_complaints()


    if not complaints:

        st.info(
            "No complaints found."
        )

    else:

        df = pd.DataFrame(
            complaints,
            columns=[
                "ID",
                "Complaint",
                "Department",
                "Confidence",
                "Date",
                "Latitude",
                "Longitude",
                "Accuracy",
                "Address",
                "Landmark"
            ]
        )


        # ====================================================
        # SEARCH
        # ====================================================

        search = st.text_input(
            "🔍 Search complaint"
        )


        if search:

            df = df[
                df["Complaint"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]


        # ====================================================
        # HISTORY TABLE
        # ====================================================

        st.dataframe(
            df,
            use_container_width=True
        )


        # ====================================================
        # DOWNLOAD
        # ====================================================

        csv = df.to_csv(
            index=False
        )

        st.download_button(
            "📥 Download CSV",
            csv,
            "complaint_history.csv",
            "text/csv"
        )