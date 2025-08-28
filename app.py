import streamlit as st

# --- Page Config ---
st.set_page_config(page_title="To-Do App", page_icon="📝", layout="centered")

# --- Session State Initialization ---
if "tasks" not in st.session_state:
    st.session_state.tasks = []

st.title("📝 Simple To-Do List (Streamlit)")

# --- Add new task ---
with st.form("task_form", clear_on_submit=True):
    new_task = st.text_input("Enter a new task:")
    submitted = st.form_submit_button("Add Task")
    if submitted and new_task.strip():
        formatted_task = new_task.title()  # Capitalize each word
        st.session_state.tasks.append({"task": formatted_task, "done": False})

# --- Show tasks ---
st.subheader("Your Tasks:")

if not st.session_state.tasks:
    st.info("No tasks yet. Add one above ☝️")
else:
    for i, task in enumerate(st.session_state.tasks):
        col1, col2 = st.columns([0.8, 0.2])
        with col1:
            checked = st.checkbox(task["task"], value=task["done"], key=f"task_{i}")
            st.session_state.tasks[i]["done"] = checked
        with col2:
            if st.button("❌", key=f"delete_{i}"):
                st.session_state.tasks.pop(i)
                st.experimental_rerun()

# --- Footer ---
st.markdown("---")
st.caption("✅ Built with Streamlit | Data resets on refresh (temporary storage)")
