import streamlit as st
import pandas as pd
import sqlite3

from auth import login, check_login


if not check_login():
    login()
    st.stop()

st.set_page_config(
    page_title="Complaint Dashboard",
    page_icon="📊",
    layout="wide"
)


st.title("📊 AI Complaint Management Dashboard")


# Database connection
conn = sqlite3.connect(
    "database/complaints.db"
)

df = pd.read_sql_query(
    "SELECT * FROM complaints",
    conn
)

conn.close()


if df.empty:

    st.warning("No complaints available.")

else:

    # Sidebar filters
    st.sidebar.header("Filters")

    departments = [
        "All"
    ] + list(df["department"].unique())


    selected_department = st.sidebar.selectbox(
        "Select Department",
        departments
    )


    if selected_department != "All":
        df = df[
            df["department"] == selected_department
        ]


    # Metrics

    col1, col2, col3 = st.columns(3)


    with col1:
        st.metric(
            "Total Complaints",
            len(df)
        )


    with col2:
        st.metric(
            "Departments",
            df["department"].nunique()
        )


    with col3:
        st.metric(
            "Average Confidence",
            f"{df['confidence'].mean():.2f}%"
        )


    st.divider()


    # Charts

    st.subheader(
        "🏢 Department Distribution"
    )

    department_count = (
        df["department"]
        .value_counts()
    )

    st.bar_chart(
        department_count
    )


    st.divider()


    # Search

    st.subheader(
        "🔍 Search Complaints"
    )

    search = st.text_input(
        "Enter keyword"
    )


    filtered_df = df


    if search:
        filtered_df = df[
            df["complaint"]
            .str.contains(
                search,
                case=False
            )
        ]


    st.subheader(
        "📋 Complaint History"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True
    )
    csv = filtered_df.to_csv(index=False)

st.download_button(
    label="📥 Download Complaint Report",
    data=csv,
    file_name="complaint_report.csv",
    mime="text/csv"
)