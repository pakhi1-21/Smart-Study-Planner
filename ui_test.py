import streamlit as st
import subprocess
import os
from pathlib import Path
import graphviz 

# Setup session states
if "page" not in st.session_state:
    st.session_state.page = "home"
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

st.set_page_config(page_title="Smart Study Planner", layout="centered")

# Home Page function
def home_page():
    st.markdown("<h1 style='text-align: center;'>Welcome To Study Planer</h1>", unsafe_allow_html=True)
    st.text("")

    st.markdown("<h3 style='text-align: center;'>Choose an option to continue:</h3>", unsafe_allow_html=True)
    col1, col2,col3,col4,col5,col6 = st.columns(6)
    with col2:
        if st.button("🔐Login"):
            st.session_state.page = "login"
    with col5:
        if st.button("📝Register"):
            st.session_state.page = "register"

# Login Page
def login_page():
    st.title("🔐 Login")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login"):
        try:
            with open("users.txt", "r") as file:
                users = {}
                for line in file:
                    parts = line.strip().split(",")
                    if len(parts) == 2:
                        u, p = parts
                        users[u.strip()] = p.strip()

            if username in users and users[username] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.page = "planner"
                st.success("✅ Login successful!")
            else:
                st.error("Invalid username or password.")
        except FileNotFoundError:
            st.error("User database not found. Please register first.")

# Register Page
def register_page():
    st.title("📝 Register")
    username = st.text_input("Choose a Username", key="register_user")
    password = st.text_input("Choose a Password", type="password", key="register_pass")
    if st.button("Register"):
        if username and password:
            try:
                existing_users = set()
                try:
                    with open("users.txt", "r") as file:
                        existing_users = {line.strip().split(",")[0] for line in file if "," in line}
                except FileNotFoundError:
                    st.warning("No Database found")

                if username in existing_users:
                    st.error("Username already exists, please choose another")
                else:
                    with open("users.txt", "a") as file:
                        file.write(f"{username},{password}\n")
                    st.success("Registration successful")
                    st.session_state.page = "login"
            except Exception as e:
                st.error(f"Registration failed: {str(e)}")
        else:
            st.error("Please fill in both fields")

# Planner Page
def planner_page():
    st.title("📚 Smart Study Planner")
    if st.session_state.logged_in:
        st.success(f"Welcome, {st.session_state.username} Buddy!")

    try:
        with open("topics1.txt", "r") as f:
            all_lines = [line.strip() for line in f if line.strip()]
            all_topics = [line.split(",")[0] for line in all_lines if "," in line]
    except FileNotFoundError:
        st.error("Topics file not found.")
        return

    if "user_input" not in st.session_state:
        st.session_state.user_input = ""

    st.session_state.user_input = st.text_input(
        "Enter a Topic and get your study plan:",
        st.session_state.user_input
    )

    if st.session_state.user_input.strip():
        suggestions = [t for t in all_topics if st.session_state.user_input.lower() in t.lower()]
        if suggestions:
            st.markdown("**Suggestions:**")
            for s in suggestions[:10]:
                st.write(f"- {s}")
        else:
            st.warning("No suggestions found.")

    col1, _, _, col5, col6, col7 = st.columns([2, 2, 1, 1, 1, 1])

    with col1:
        generate_clicked = st.button("Generate Plan")

    with col7:
        myplan_clicked = st.button("My Plan")

    if generate_clicked and st.session_state.user_input.strip():
        with open("input.txt", "w") as file:
            file.write(st.session_state.user_input.strip())

        try:
            subprocess.run(["study_planner.exe"], check=True)
            st.success("✅ Study plan generated.")

            with open("output.txt", "r") as file:
                output_lines = file.read().strip().split('\n')

            if output_lines:
                st.markdown("<h3 style='text-align: center;'>📖 Your Study Plan:</h3>", unsafe_allow_html=True)
                st.success("Note: Start from Bottom to Top")

                # Lines before first blank line
                with open("output.txt", "r") as f:
                    lines = f.readlines()
                lines_before_empty = []
                for line in lines:
                    if line.strip() == "":
                        break
                    lines_before_empty.append(line.strip())
                st.code("\n".join(lines_before_empty))

                # Line immediately after first blank line
                lines_after_empty = []
                for i in range(len(lines) - 1):
                    if lines[i].strip() == "":
                        next_line = lines[i + 1].strip()
                        if next_line:
                            lines_after_empty.append(next_line)
                if lines_after_empty:
                    st.success(f"{lines_after_empty[0]}")

                # Suggested topics after second blank line
                count = 0
                collecting = False
                lines_after_second_blank = []
                for line in lines:
                    if line.strip() == "":
                        count += 1
                        if count == 2:
                            collecting = True
                        continue
                    if collecting:
                        lines_after_second_blank.append(line.strip())

                st.markdown("<p style='color:blue; text-align: center; font-size: 22px;'>Suggested Topics to Study:</p>", unsafe_allow_html=True)
                if lines_after_second_blank:
                    st.code("\n".join(lines_after_second_blank), language="text")

                # Save to Downloads
                downloads_path = str(Path.home() / "Downloads")
                filename = f"{st.session_state.username}.txt"
                file_path = os.path.join(downloads_path, filename)

                with open(file_path, "w") as f:
                    f.write("\n".join(lines_before_empty) + "\n\n" + "\n".join(lines_after_second_blank))

                # Save reference to user's last plan
                with open("user_files.txt", "a") as f:
                    f.write(f"{st.session_state.username},{file_path}\n")

                st.text("")
                st.download_button(
                    label="Download Plan",
                    data="\n".join(lines_before_empty) + "\n\n" + "\n".join(lines_after_second_blank),
                    file_name=filename,
                    mime="text/plain",
                )
            else:
                st.warning("No content found in the output file.")
        except Exception as e:
            st.error(f"Failed to generate or display the plan: {e}")

    if myplan_clicked:
        st.session_state.page = "last_saved_plan"

    # Logout and Show Flowchart buttons
    col1, _, _, col5, col6, col7 = st.columns([2, 2, 1, 1, 1, 1])

    # Logout Button
    with col7:
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.page = "home"

    # Show Flowchart button
    with col1:
        show_flowchart = st.button("Show Flowchart", key="show_flowchart_button")

    # Flowchart rendering function
    def create_flowchart():
        st.success("Flowchart is ready")
        with st.expander("Flowchart Output", expanded=True):
            try:
                with open("output.txt", "r") as f:
                    lines = f.readlines()
                    for index, line in enumerate(lines):
                        if line.strip():
                            formatted_line = f"""
                            <div style="border: 3px solid #00AFFF; padding: 25px; 
                                        border-radius: 12px; background-color: #071330; 
                                        text-align: center; margin-bottom: 18px;">
                                <span style="font-size: 22px; font-weight: bold; color: #FFFFFF;">{line.strip()}</span>
                            </div>
                            """
                            st.markdown(formatted_line, unsafe_allow_html=True)

                            if index + 1 < len(lines) and lines[index + 1].strip():
                                st.markdown("<h3 style='text-align: center; font-size: 40px; color: #00AFFF;'>⬇</h3>", unsafe_allow_html=True)
                        else:
                            break
            except FileNotFoundError:
                st.error("The file 'output.txt' was not found.")

    if st.session_state.logged_in and 'show_flowchart' in locals() and show_flowchart:
        create_flowchart()



# Last Saved Plan
def last_saved_plan():
    found = False
    try:
        with open("user_files.txt", "r") as user_file:
            for line in user_file:
                if line.startswith(st.session_state.username + ","):
                    last_plan = line.strip().split(",")[1]
                    with open(last_plan, 'r') as plan_file:
                        #plan_content = plan_file.readlines()
                        st.subheader("📄 Your Last Saved Plan:")
                        ####################################################################################
                        # to get all the lines before the first blank line
                        with open(last_plan, "r") as f:
                            lines = plan_file.readlines()

                        lines_before_empty = []
                        for line in lines:
                            if line.strip() == "":  # Stop at the first blank line
                                break
                            lines_before_empty.append(line.strip())  # Add non-empty lines before the first blank line
                        st.code("\n".join(lines_before_empty))

        #to get the line immediately after the first blank line
                        with open(last_plan, "r") as f:
                            lines = f.readlines()

                        lines_after_empty = []
                        for i in range(len(lines) - 1):
                            if lines[i].strip() == "":
                                next_line = lines[i + 1].strip()
                                if next_line:
                                    lines_after_empty.append(next_line)
                        st.success(f"{lines_after_empty[0]}")

        #to get the suggested topics line 
                        with open(last_plan, "r") as f:
                            lines = f.readlines()
                        count = 0
                        collecting = False
                        lines_after_second_blank = []

                        for line in lines:
                            if line.strip() == "":
                                count += 1
                                if count == 2:
                                    collecting = True  # Start collecting from the next line
                                continue
                            if collecting:
                                lines_after_second_blank.append(line.strip())

                        st.markdown("<p style='color:blue; text-align: center; font-size: 22px;'>Suggested Topics to Study:</p>", unsafe_allow_html=True)

                        if lines_after_second_blank:
                            st.code("\n".join(lines_after_second_blank), language="text")
                        

                        ####################################################################################
                        found = True
                        break
            if not found:
                st.warning("No plan found for this user.")
    except FileNotFoundError:
        st.warning("No saved plans yet.")

    st.write("")
    if st.button("Back to Planner"):
        st.session_state.page = "planner"








# Routing
if st.session_state.page == "home":
    home_page()
elif st.session_state.page == "login":
    login_page()
elif st.session_state.page == "register":
    register_page()
elif st.session_state.page == "last_saved_plan":
    if st.session_state.logged_in:
        last_saved_plan()
    else:
        st.warning("Please log in to access your last saved plan.")
elif st.session_state.page == "planner":
    if st.session_state.logged_in:
        planner_page()
    else:
        st.warning("Please log in to access the planner.")
