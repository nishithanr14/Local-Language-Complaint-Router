# 🏛️ Local Language Complaint Router

An AI-powered multilingual civic complaint routing system that accepts complaints in **English, Kannada, or mixed Kannada-English text**, predicts the appropriate government department, identifies the complaint location, and provides relevant verified contact information.

The current implementation primarily focuses on **Karnataka, India**, with location-based contact coverage for supported districts and taluks.

---

## 📌 Overview

Citizens often face difficulties in identifying the correct government department to approach for local civic issues such as:

* 🛣️ Road problems
* 💧 Water supply issues
* 🧹 Sanitation complaints
* ⚡ Electricity problems
* 🚦 Traffic-related issues
* 🏛️ Municipal problems
* And other civic complaints

The **Local Language Complaint Router** simplifies this process.

A user can enter a complaint in **English, Kannada, or mixed-language text**. The machine learning model analyzes the complaint and predicts the most appropriate department.

The application also allows the user to select the location where the complaint occurred using **GPS or an interactive map**. The location is reverse-geocoded to obtain the address, district, and taluk, which are then used to provide relevant contact information.

---

## ✨ Key Features

### 🤖 AI-Based Complaint Classification

* Accepts English complaints
* Accepts Kannada complaints
* Supports mixed Kannada-English complaints
* Uses machine learning to classify complaints
* Displays prediction confidence

### 📍 Location-Based Complaint Routing

Users can select the complaint location using:

* Current GPS location
* Interactive map selection

The application uses reverse geocoding to determine:

* Address
* City/Town
* District
* Taluk

### 📞 Location-Based Contact Information

Based on the selected location and predicted department, the application attempts to provide the relevant verified contact number.

The system includes:

* Karnataka district administration contacts
* Taluk-level contacts where available
* Department-specific contacts where verified
* MESCOM contacts for electricity complaints in supported Dakshina Kannada locations
* CESCOM contacts for electricity complaints in supported Mysuru locations
* Udupi district/taluk contacts
* Mysuru district/taluk contacts
* Dakshina Kannada district/taluk contacts

### 📊 Dashboard

The application provides an analytics dashboard showing:

* Total complaints
* Number of departments
* Average prediction confidence
* Department-wise complaint distribution
* Complaint distribution chart
* AI confidence analysis
* Recent complaints

### 📋 Complaint History

Users can:

* View previously submitted complaints
* Search complaint history
* View prediction details
* View complaint locations
* Download complaint history as CSV

### 🔐 User Authentication

The application includes:

* User registration
* Login
* Password recovery
* Logout

User and complaint information is stored using SQLite.

---

## 🧠 Machine Learning

The complaint classification system uses a trained machine learning model to identify the appropriate department from the complaint text.

### ML Pipeline

```text
User Complaint
      ↓
Text Preprocessing
      ↓
TF-IDF Vectorization
      ↓
Machine Learning Classifier
      ↓
Predicted Department
      ↓
Prediction Confidence
```

The trained model and vectorizer are stored in:

```text
model/
├── classifier.pkl
└── vectorizer.pkl
```

---

## 📍 Location Processing

The application uses the following workflow:

```text
GPS / Map Location
        ↓
Latitude & Longitude
        ↓
Reverse Geocoding
        ↓
Address
        ↓
District + Taluk
        ↓
Contact Database
        ↓
Relevant Contact Information
```

Reverse geocoding is performed using **OpenStreetMap Nominatim** through the `geopy` library.

---

## 🇮🇳 Current Scope & Limitations

### Karnataka — Current Focus

The current version of the application is primarily focused on **Karnataka, India**.

The contact-routing system currently uses verified contact information for supported Karnataka locations, including district-level, taluk-level, and department-specific contacts where available.

The project is being developed with Karnataka as the initial geographical scope so that the complaint-routing and location-based contact system can be tested and validated before expanding further.

### Outside Karnataka

At present, the application **does not provide verified contact numbers for locations outside Karnataka**.

If a user selects a location in another Indian state, the application may still be able to identify the location through GPS and reverse geocoding. However, location-based government contact information for those states is **not currently included in the contact database**.

This is an intentional limitation of the current version.

### Future Expansion

Support for other Indian states may be implemented in future stages by adding:

* State-level contact databases
* District administration contacts
* Taluk/local administration contacts
* Department-specific government contacts
* Electricity department contacts
* Water supply contacts
* Sanitation contacts
* Traffic contacts
* Municipal contacts

The long-term goal is to expand the project from a **Karnataka-focused civic complaint router** into a broader **multilingual India-wide complaint routing platform**.

---

## 🗂️ Project Structure

```text
Local-Language-Complaint-Router/
│
├── app.py
├── auth.py
├── dashboard.py
├── model_evaluation.py
├── train_model.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── complaints.csv
│   ├── data_department.json
│   ├── department_contacts.py
│   ├── karnataka_district_contacts.py
│   ├── mescom_contacts.py
│   ├── mysuru_contacts.py
│   └── udupi_contacts.py
│
├── model/
│   ├── classifier.pkl
│   └── vectorizer.pkl
│
├── pages/
│   ├── Dashboard.py
│   └── History.py
│
└── utils/
    └── database.py
```

---

## 🛠️ Technologies Used

### Programming Language

* Python

### Machine Learning

* Scikit-learn
* Joblib
* Pandas
* NumPy

### Web Application

* Streamlit
* Streamlit-Folium
* Streamlit Geolocation

### Maps & Location

* Folium
* OpenStreetMap
* Nominatim
* Geopy

### Visualization

* Plotly

### Database

* SQLite

### Development Tools

* VS Code
* Git
* GitHub
* Streamlit

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/nishithanr14/Local-Language-Complaint-Router.git
```

Navigate into the project directory:

```bash
cd Local-Language-Complaint-Router
```

---

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

---

## 🔐 Security & Configuration

The project is designed so that sensitive configuration should not be committed to GitHub.

The following types of files should remain private:

```text
.env
.streamlit/secrets.toml
*.db
```

These are included in `.gitignore`.

If API keys, credentials, tokens, or other secrets are required in future versions, they should be stored using environment variables or Streamlit secrets rather than directly inside the source code.

**Never commit passwords, API keys, access tokens, or private credentials to GitHub.**

---

## 🗃️ Database

The application uses **SQLite** for storing complaint information.

The database stores information such as:

* Complaint text
* Predicted department
* Prediction confidence
* Latitude
* Longitude
* Location accuracy
* Address
* Landmark
* Date/time

The SQLite database is intentionally excluded from Git tracking using `.gitignore`.

---

## 📞 Contact Database Design

The project separates contact information into multiple files so that location-specific information can be maintained independently.

Examples include:

```text
data/
├── department_contacts.py
├── karnataka_district_contacts.py
├── mescom_contacts.py
├── mysuru_contacts.py
└── udupi_contacts.py
```

This allows the project to distinguish between:

* District administration contacts
* Local/taluk administration contacts
* Department-specific contacts
* Electricity contacts
* District fallback contacts

Only contacts with verified phone numbers should be presented as verified contacts by the application.

---

## 🔄 Application Workflow

```text
              User
                │
                ▼
       Select Complaint Location
                │
        ┌───────┴────────┐
        ▼                ▼
   Current GPS       Map Selection
        │                │
        └───────┬────────┘
                ▼
        Reverse Geocoding
                │
                ▼
       Address / District
          / Taluk
                │
                ▼
        Enter Complaint
                │
                ▼
       ML Classification
                │
                ▼
       Predicted Department
                │
                ▼
       Contact Database
                │
                ▼
     Relevant Contact Number
```

---

## 🎯 Example

A user can enter a complaint such as:

```text
Water supply illa from yesterday
```

The application processes the complaint and predicts the relevant department.

It then uses the selected complaint location to identify the corresponding district/taluk and displays available verified contact information.

---

## 📊 Dashboard Example

The dashboard provides visual insights into submitted complaints, including:

* Department-wise complaint counts
* Prediction confidence
* Total number of complaints
* Recent complaints

This can help understand the distribution of civic complaints and the performance of the routing system.

---

## 🚀 Future Improvements

Potential future improvements include:

* 🌐 Support for all Indian states
* 🗣️ More Indian regional languages
* 🧠 Improved multilingual NLP models
* 📍 More accurate location-to-administration mapping
* 📞 Expanded verified government contact database
* 🏛️ More department-specific contacts
* 🔔 Complaint status tracking
* 👤 Citizen complaint profiles
* 📱 Mobile-friendly interface
* 📨 Integration with official complaint submission portals
* 📈 Advanced complaint analytics
* 🗺️ Complaint heatmaps
* 🔄 Automatic updates to government contact information

---

## 🎓 Project Purpose

This project demonstrates how **Artificial Intelligence, Natural Language Processing, geolocation, and civic data** can be combined to simplify access to government services.

Instead of requiring citizens to determine:

> "Which department should I contact?"

the system attempts to answer:

> **"What department handles my complaint, where should it be routed, and which verified contact can I use?"**

The project is currently focused on Karnataka and is intended to serve as a foundation for future expansion.

---

## 👩‍💻 Author

**Nishitha NR**

B.E. — Artificial Intelligence & Data Science

---

## 📄 License

This project is intended for educational and project-development purposes.

Before using government contact information in a production system, users should independently verify that the contact details are current and officially published.

---

## ⭐ Acknowledgements

This project uses open-source technologies and services including:

* Python
* Streamlit
* Scikit-learn
* Folium
* OpenStreetMap
* Nominatim
* Geopy
* Plotly
* SQLite

---

## 🔗 Project Links

**GitHub Repository:**
https://github.com/nishithanr14/Local-Language-Complaint-Router

**Live Streamlit Application:**
https://local-language-complaint-router-2nuwfz2ayjva8zgywdjyvz.streamlit.app/
