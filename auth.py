import streamlit as st

from utils.database import (
    register_user,
    login_user,
    reset_password
)



# ---------------- LOGIN ----------------

def login():

    st.title("🔐 Local Complaint Router Login")


    username = st.text_input(
        "Username"
    )


    password = st.text_input(
        "Password",
        type="password"
    )


    if st.button("Login"):

        if login_user(username, password):

            st.session_state["logged_in"] = True
            st.session_state["username"] = username

            st.success(
                "Login successful!"
            )

            st.rerun()


        else:

            st.error(
                "Invalid username or password"
            )



# ---------------- REGISTER ----------------

def register():

    st.title("📝 Create New Account")


    username = st.text_input(
        "Username"
    )


    email = st.text_input(
        "Email"
    )


    password = st.text_input(
        "Password",
        type="password"
    )


    if st.button("Register"):


        if username == "" or email == "" or password == "":

            st.warning(
                "Please fill all fields"
            )


        else:

            result = register_user(
                username,
                email,
                password
            )


            if result:

                st.success(
                    "Account created successfully! Please login."
                )


            else:

                st.error(
                    "Username or Email already exists"
                )



# ---------------- FORGOT PASSWORD ----------------

def forgot_password():

    st.title("🔑 Forgot Password")


    username = st.text_input(
        "Enter your username"
    )


    new_password = st.text_input(
        "Enter new password",
        type="password"
    )


    confirm_password = st.text_input(
        "Confirm new password",
        type="password"
    )


    if st.button("Reset Password"):


        if username == "" or new_password == "":

            st.warning(
                "Please fill all fields"
            )


        elif new_password != confirm_password:

            st.error(
                "Passwords do not match"
            )


        else:

            result = reset_password(
                username,
                new_password
            )


            if result:

                st.success(
                    "Password changed successfully! Please login."
                )


            else:

                st.error(
                    "Username not found"
                )



# ---------------- SESSION CHECK ----------------

def check_login():

    if "logged_in" not in st.session_state:

        st.session_state["logged_in"] = False


    return st.session_state["logged_in"]



# ---------------- LOGOUT ----------------

def logout():

    st.session_state["logged_in"] = False


    if "username" in st.session_state:

        del st.session_state["username"]