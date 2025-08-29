# app.py
import streamlit as st
import json
from pathlib import Path
from uuid import uuid4
from datetime import datetime, date

# ---------- Config ----------
TASKS_FILE = Path(__file__).parent / "tasks.json"

# ---------- Helpers ----------
def load_tasks():
    try:
        if TASKS_FILE.exists():
            text = TASKS_FILE.read_text(encoding="utf-8").strip()
            if not text:
                return []
            data = json.loads(text)
            if isinstance(data, list):
                return data
        return []
    except json.JSONDecodeError:
        return []
    except Exception:
        return []

def save_tasks(tasks):
    try:
        TASKS_FILE.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        st.error(f"Failed to save tasks: {e}")

def add_task(text: str, deadline=None, details="", priority="Normal", category="General"):
    t = text.strip().title()
    if not t:
        return
    tasks = st.session_state.tasks
    tasks.append({
        "id": str(uuid4()),
        "task": t,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "deadline": str(deadline) if deadline else "",
        "details": details.strip(),
        "priority": priority,
        "category": category
    })
    save_tasks(tasks)

def toggle_done(task_id: str):
    for t in st.session_state.tasks:
        if t["id"] == task_id:
            t["done"] = not bool(t.get("done", False))
            break
    save_tasks(st.session_state.tasks)

def delete_task(task_id: str):
    st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task_id]
    save_tasks(st.session_state.tasks)

def delete_completed():
    st.session_state.tasks = [t for t in st.session_state.tasks if not t.get("done", False)]
    save_tasks(st.session_state.tasks)

def edit_task(task_id: str, new_text: str, new_deadline=None, new_details="", new_priority="Normal", new_category="General"):
    for t in st.session_state.tasks:
        if t["id"] == task_id:
            t["task"] = new_text.strip().title()
            t["deadline"] = str(new_deadline) if new_deadline else ""
            t["details"] = new_details.strip()
            t["priority"] = new_priority
            t["category"] = new_category
            break
    save_tasks(st.session_state.tasks)

def get_task_color(task):
    """Return color based on deadline, completion, and priority."""
    if task.get("done"):
        return "green"

    # Overdue check
    if task.get("deadline"):
        try:
            dl = date.fromisoformat(task["deadline"])
            if dl < date.today():
                return "red"
        except:
            pass

    # Priority color
    if task.get("priority") == "High":
        return "orange"
    elif task.get("priority") == "Low":
        return "blue"

    return "black"

# ---------- Init ----------
if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()

if "editing_id" not in st.session_state:
    st.session_state.editing_id = None

# ---------- UI ----------
st.set_page_config(page_title="To-Do (Streamlit + JSON)", page_icon="📝", layout="centered")
st.title("📝 To-Do App (JSON Storage)")

# Add form
with st.form("add_task_form", clear_on_submit=True):
    new_task = st.text_input("Enter a new task")
    new_deadline = st.date_input("Deadline (optional)", value=None)
    new_details = st.text_area("Details / Notes (optional)", "")
    new_priority = st.selectbox("Priority", ["Low", "Normal", "High"], index=1)
    new_category = st.text_input("Category (optional)", "General")

    submitted = st.form_submit_button("Add Task")
    if submitted:
        if new_task.strip():
            add_task(
                new_task,
                new_deadline if new_deadline != date.today() else None,
                new_details,
                new_priority,
                new_category
            )
            st.success("Task added!")
            st.rerun()
        else:
            st.warning("Please enter a non-empty task.")

# Controls row
col_left, col_right = st.columns([0.7, 0.3])
with col_left:
    st.write(f"Total tasks: **{len(st.session_state.tasks)}**")
with col_right:
    if st.button("🧹 Delete Completed"):
        delete_completed()
        st.success("Deleted completed tasks.")
        st.rerun()

st.markdown("---")

# ---------- Filters & Sorting ----------
st.subheader("🔎 Filters & Sorting")
col1, col2, col3, col4 = st.columns(4)

with col1:
    filter_status = st.selectbox("Status", ["All", "Completed", "Pending"])
with col2:
    filter_priority = st.selectbox("Priority", ["All", "Low", "Normal", "High"])
with col3:
    filter_category = st.text_input("Category filter")
with col4:
    sort_by = st.selectbox("Sort by", ["Created", "Deadline", "Priority", "Task Name"])

# Apply filters
filtered_tasks = st.session_state.tasks
if filter_status == "Completed":
    filtered_tasks = [t for t in filtered_tasks if t.get("done")]
elif filter_status == "Pending":
    filtered_tasks = [t for t in filtered_tasks if not t.get("done")]

if filter_priority != "All":
    filtered_tasks = [t for t in filtered_tasks if t.get("priority") == filter_priority]

if filter_category.strip():
    filtered_tasks = [t for t in filtered_tasks if t.get("category","").lower() == filter_category.strip().lower()]

# Sorting
if sort_by == "Created":
    filtered_tasks = sorted(filtered_tasks, key=lambda x: x.get("created_at", ""))
elif sort_by == "Deadline":
    filtered_tasks = sorted(filtered_tasks, key=lambda x: x.get("deadline") or "9999-12-31")
elif sort_by == "Priority":
    order = {"High": 1, "Normal": 2, "Low": 3}
    filtered_tasks = sorted(filtered_tasks, key=lambda x: order.get(x.get("priority","Normal"), 2))
elif sort_by == "Task Name":
    filtered_tasks = sorted(filtered_tasks, key=lambda x: x.get("task","").lower())

# ---------- Task List ----------
if not filtered_tasks:
    st.info("No tasks match the filters ☝️")
else:
    for t in filtered_tasks:
        cols = st.columns([0.55, 0.15, 0.15, 0.15])
        color = get_task_color(t)

        with cols[0]:
            if st.session_state.editing_id == t["id"]:
                # Editing form
                new_text = st.text_input("Edit Task", value=t["task"], key=f"edit_{t['id']}")
                new_deadline = st.date_input(
                    "Deadline (optional)",
                    value=date.fromisoformat(t["deadline"]) if t.get("deadline") else date.today(),
                    key=f"deadline_{t['id']}"
                )
                new_details = st.text_area("Details / Notes (optional)", t.get("details", ""), key=f"details_{t['id']}")
                new_priority = st.selectbox("Priority", ["Low", "Normal", "High"], 
                                            index=["Low", "Normal", "High"].index(t.get("priority", "Normal")),
                                            key=f"priority_{t['id']}")
                new_category = st.text_input("Category (optional)", t.get("category", "General"), key=f"cat_{t['id']}")

                if st.button("💾 Save", key=f"save_{t['id']}"):
                    edit_task(t["id"], new_text, new_deadline, new_details, new_priority, new_category)
                    st.session_state.editing_id = None
                    st.rerun()
                if st.button("❌ Cancel", key=f"cancel_{t['id']}"):
                    st.session_state.editing_id = None
                    st.rerun()
            else:
                # Display task with color
                style = f"color:{color};"
                status_icon = "✅ ~~" if t.get("done") else "🔲 "
                end_wrap = "~~" if t.get("done") else ""

                st.markdown(
                    f"<div style='{style}'>{status_icon}{t['task']}{end_wrap}</div>"
                    f"<small>Added: {t.get('created_at','-')}</small>",
                    unsafe_allow_html=True
                )

                if t.get("deadline"):
                    st.caption(f"🗓 Deadline: {t['deadline']}")
                if t.get("details"):
                    st.caption(f"📝 {t['details']}")
                if t.get("priority"):
                    st.caption(f"⭐ Priority: {t['priority']}")
                if t.get("category"):
                    st.caption(f"🏷 Category: {t['category']}")

        with cols[1]:
            label = "Undo" if t.get("done") else "Done"
            if st.button(label, key=f"done_{t['id']}"):
                toggle_done(t["id"])
                st.rerun()

        with cols[2]:
            if st.button("✏️ Edit", key=f"edit_{t['id']}"):
                st.session_state.editing_id = t["id"]
                st.rerun()

        with cols[3]:
            if st.button("🗑️ Delete", key=f"del_{t['id']}"):
                delete_task(t["id"])
                st.rerun()

st.markdown("---")
