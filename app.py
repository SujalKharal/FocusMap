import streamlit as st 
import matplotlib.pyplot as plt

st.header("Focus Map For Students")
st.subheader("Get Work Priorization And Boost Your Study")
if "Rerun" in st.session_state and st.session_state["Rerun"] == True:
    st.error("Please Enter The Task Name")
    st.session_state["Rerun"] = False

if not "Continue" in st.session_state:
    tasks = {}
    st.session_state["Continue"] = True
    st.session_state["tasks"] = {}
else:
    tasks = st.session_state["tasks"]

if not "LastHadDeleted" in st.session_state:
    st.session_state["LastHadDeleted"] = False
if not "DeleteTask" in st.session_state:
    st.session_state["DeleteTask"] = None
if "OverwriteTask" in st.session_state:
    decision = st.session_state["OverwriteTask"]
    if decision != None:
        if decision and "PendingTask" in st.session_state and st.session_state["PendingTask"] != None:
            pendingTask = st.session_state["PendingTask"]
            tasks[pendingTask["TaskName"]] = pendingTask.copy()
            tasks[pendingTask["TaskName"]].pop("TaskName", None)
            st.session_state["tasks"] = tasks
            st.session_state["OverwriteTask"] = None
            st.session_state["PendingTask"] = None
        else:
            st.session_state["OverwriteTask"] = None

if not "visiblity" in st.session_state:
    st.session_state["visiblity"] = None

if not "OverwriteTask" in st.session_state:
    st.session_state["OverwriteTask"] = None

if not "PendingTask" in st.session_state:
    st.session_state["PendingTask"] = None
@st.dialog("Confirm Action")
def show_popup(task, dismissible = False):
    st.write(f"The Task '{task}' Already Exists")
    st.write("Would You Like To Overwrite The Previous Task")
    if st.button("Yes"):
        st.session_state["OverwriteTask"] = True     
        st.rerun() 
    elif st.button("No"):
        st.session_state["OverwriteTask"] = False
        st.session_state["PendingTask"] = None
        st.rerun() 

with st.form("Data Regarding Task"):
    subject = st.text_input("Enter The Subject")
    task = st.text_input("Enter The Task Name")
    difficulty = st.number_input("Enter The Difficulty On The Scale Of 1-5", min_value = 1, max_value = 5)
    marksWeight = st.number_input("Enter The Marks Weight On The Scale Of 1-25", min_value=0, max_value = 25)
    confidence = st.number_input("Enter The Confidence You Possess On The Scale of 1-5", min_value = 1, max_value = 5)
    urgency = st.number_input("Enter The Amount Of Days You Have To Do This Task(deadline)",min_value = 1)
    if marksWeight > 25:
        UPDmarksWeight = 27.7777777778
    else:
        UPDmarksWeight = marksWeight
    priority_score =  ((1/urgency)/4) + 0.009*UPDmarksWeight+((1/confidence)/4) + (difficulty/20)

    submitButton = st.form_submit_button("Submit")
    if submitButton:
        if not task.strip():
            st.session_state["Rerun"] = True
            st.rerun()
        if task in tasks:
            st.session_state["PendingTask"] = {
                "TaskName" : task,
                "subject" : subject,
                "difficulty" : difficulty,
                "weight" : marksWeight,
                "confidence" : confidence,
                "urgency" : urgency,
                "priority_score" : priority_score
            }
            show_popup(task)
        else:
            tasks[task] = {"subject" : subject,
                            "difficulty" : difficulty,
                            "weight" : marksWeight,
                            "confidence" : confidence,
                            "urgency" : urgency,
                            "priority_score" : priority_score
                    }
            st.text("Task Added Successfully")
    st.session_state["tasks"] = tasks
            
def get_priorityScore(taskName):
    return tasks[taskName]["priority_score"]
    
OrderedTasks = sorted(tasks, key = get_priorityScore, reverse = True)

if st.session_state["visiblity"]: 
    expanded = True
else:
    expanded = False
with st.expander("Tasks", expanded = expanded):
    if tasks == {}:
        st.write("No Tasks Have Been Added")
        st.session_state["visiblity"] = True
    for task in OrderedTasks:
        st.write(task + f" , Priority : {(tasks[task]["priority_score"])*100 : .2f}%")
        if st.button(f"Delete the task, {task}"):
            st.session_state["DeleteTask"] = task
            print("Deleting Button Activated")
            st.session_state["tasks"] = tasks
            if "DeleteTask" in st.session_state:
                if st.session_state["DeleteTask"] != None:
                    taskToDelete = st.session_state["DeleteTask"]
                    st.session_state["visiblity"] = True
                    tasks.pop(taskToDelete, None)
                    st.session_state["DeleteTask"] = None
                    st.session_state["tasks"] = tasks
                    st.session_state["LastHadDeleted"] = True
                    
    
urgency = []
importance = []
for task in tasks.keys():
    urgencyValue = 1/(tasks[task]["urgency"])

    
    difficulty = tasks[task]["difficulty"]
    confidence = tasks[task]["confidence"]
    marksWeight = tasks[task]["weight"]
    
    if marksWeight > 25:
        UPDmarksWeight = 26
    else:
        UPDmarksWeight = marksWeight
    importanceValue =(difficulty/5 + 1/confidence + UPDmarksWeight/26)/3
    urgency.append([urgencyValue, task])
    importance.append([importanceValue, task])

x = []
y = []
for val in urgency:
    x.append(val[0])
for val in importance:
    y.append(val[0])

fig , ax = plt.subplots()
ax.scatter(x,y, color = "red", alpha = 0.7  )

for i, (x1, y1, label) in enumerate(zip(x, y, tasks.keys())):
    ax.annotate(label, (x1, y1), xytext=(5, i*3), textcoords="offset points")

ax.set_xlim(-0.05,1.05)
ax.set_ylim(-0.05,1.05)

ax.set_xlabel("Urgency")
ax.set_ylabel("Importance")
ax.set_title("Focus Map")

ax.axvline(x = 0.5, color = "grey", linestyle = "-")
ax.axhline(y = 0.5, color = "grey", linestyle = "-")

ax.text(0.2,0.2,"Low Priority", fontsize=10,color = "grey")
ax.text(0.2,0.7,"Important", fontsize=10,color = "grey")
ax.text(0.7,0.2,"Urgent!!", fontsize=10,color = "grey")
ax.text(0.6,0.7,"First Priority(DO NOW)", fontsize=10,color = "grey")
st.pyplot(fig)

if st.session_state["LastHadDeleted"] == True:
    st.session_state["LastHadDeleted"] = False
    st.rerun()
