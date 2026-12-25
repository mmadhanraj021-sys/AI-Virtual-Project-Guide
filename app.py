import streamlit as st
import sqlite3
import json

# PAGE SETTINGS
st.set_page_config(
    page_title="AI Virtual Project Guide",
    page_icon="🚀",
    layout="wide"
)

# DATABASE SETUP
conn = sqlite3.connect("projects.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    description TEXT,
    deadline TEXT,
    template TEXT,
    tasks TEXT
)
""")
conn.commit()

# PROJECT TEMPLATES
templates = {
    "AI Student Assistant": [
        "Collect student requirements",
        "Research AI technologies",
        "Design user interface",
        "Develop Python application",
        "Test AI features",
        "Prepare documentation"
    ],
    "Online Shopping System": [
        "Collect shopping requirements",
        "Design product catalogue",
        "Develop login system",
        "Create shopping cart",
        "Implement payment workflow",
        "Test the application"
    ],
    "Hospital Management System": [
        "Collect hospital requirements",
        "Design patient database",
        "Develop registration system",
        "Create appointment module",
        "Implement billing module",
        "Test the application"
    ]
}

# APPLICATION TITLE
st.title("🚀 AI Virtual Project Guide")
st.subheader("Plan, Manage and Execute Your Projects")

st.write("Welcome! Let's plan your next project.")

# CREATE PROJECT
st.header("📚 Choose a Project Template")

selected_template = st.selectbox(
    "Select a project template",
    list(templates.keys())
)

project_name = st.text_input("Enter your project name")
description = st.text_area("Describe your project")
deadline = st.date_input("Select project deadline")

if st.button("Create Project"):
    if project_name.strip():
        cursor.execute("""
        INSERT INTO projects
        (name, description, deadline, template, tasks)
        VALUES (?, ?, ?, ?, ?)
        """, (
            project_name.strip(),
            description,
            str(deadline),
            selected_template,
            json.dumps([
                {"name": task, "completed": False}
                for task in templates[selected_template]
            ])
        ))

        conn.commit()
        st.success("Project saved successfully!")
    else:
        st.warning("Please enter your project name.")

# SAVED PROJECTS
st.divider()
st.header("📁 My Saved Projects")

cursor.execute("SELECT * FROM projects ORDER BY id DESC")
saved_projects = cursor.fetchall()

if saved_projects:

    project_options = {
        f"{p[1]} (ID: {p[0]})": p for p in saved_projects
    }

    selected_project = st.selectbox(
        "Open a saved project",
        list(project_options.keys())
    )

    project = project_options[selected_project]

    project_id = project[0]
    tasks = json.loads(project[5])

    st.subheader("📋 Project Details")
    st.write("**Project:**", project[1])
    st.write("**Description:**", project[2])
    st.write("**Deadline:**", project[3])
    st.write("**Template:**", project[4])

    st.divider()
    st.header("🤖 Suggested Project Tasks")

    completed = 0

    for i, task in enumerate(tasks):
        task["completed"] = st.checkbox(
            task["name"],
            value=task["completed"],
            key=f"project_{project_id}_task_{i}"
        )

        if task["completed"]:
            completed += 1

    total = len(tasks)
    progress = completed / total if total else 0

    st.header("📊 Project Progress")
    st.progress(progress)

    st.write(f"Completed: {completed}/{total} tasks")
    st.write(f"Progress: {progress * 100:.0f}%")

    if st.button("💾 Save Task Progress"):
        cursor.execute(
            "UPDATE projects SET tasks = ? WHERE id = ?",
            (json.dumps(tasks), project_id)
        )
        conn.commit()
        st.success("Task progress saved successfully!")

else:
    st.info("No saved projects yet. Create your first project above.")

conn.close()
# PROJECT RISK IDENTIFICATION SYSTEM

st.divider()
st.header("⚠️ Project Risk Identification")

st.write("Identify common risks and find possible solutions.")

risk_data = {
    "AI Student Assistant": [
        ("AI model accuracy", "Test with different student queries."),
        ("Insufficient training data", "Collect more relevant data."),
        ("Technical difficulties", "Research alternative Python libraries."),
        ("Project deadline delay", "Create weekly milestones.")
    ],
    "Online Shopping System": [
        ("Payment integration failure", "Test payment workflows carefully."),
        ("Security issues", "Use secure authentication methods."),
        ("Database errors", "Validate database operations."),
        ("Project deadline delay", "Create weekly milestones.")
    ],
    "Hospital Management System": [
        ("Patient data security", "Apply proper access controls."),
        ("Database errors", "Test database operations."),
        ("Appointment conflicts", "Validate appointment schedules."),
        ("Project deadline delay", "Create weekly milestones.")
    ]
}

if saved_projects:
    st.write("Risk analysis for:", project[1])

    for risk, solution in risk_data[project[4]]:
        st.warning("Risk: " + risk)
        st.info("Suggested solution: " + solution)



# PROJECT PROGRESS REPORT

st.divider()
st.header("📊 Project Progress Report")

if saved_projects:
    st.write("Project:", project[1])

    pending = total - completed

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total)
    col2.metric("Completed Tasks", completed)
    col3.metric("Pending Tasks", pending)

    st.subheader("Completion Overview")

    st.bar_chart({
        "Tasks": {
            "Completed": completed,
            "Pending": pending
        }
    })

    st.success(f"Your project is {progress * 100:.0f}% completed.")
else:
    st.info("Create a project to view the progress report.")
# AUTOMATIC PROJECT DOCUMENTATION

st.divider()
st.header("📄 Automatic Project Documentation")

if saved_projects:
    report = f"""
# PROJECT DOCUMENTATION

Project Name: {project[1]}

Project Description: {project[2]}

Deadline: {project[3]}

Project Template: {project[4]}

## Project Tasks
"""

    for task in tasks:
        status = "Completed" if task["completed"] else "Pending"
        report += f"\n- {task['name']} : {status}"

    report += f"""

## Project Progress

Completed Tasks: {completed}/{total}

Overall Progress: {progress * 100:.0f}%
"""

    st.download_button(
        label="📥 Download Project Documentation",
        data=report,
        file_name="Project_Documentation.md",
        mime="text/markdown"
    )
else:
    st.info("Create a project to generate documentation.")
conn.close()