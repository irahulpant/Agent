from streamlit_autorefresh import st_autorefresh
from datetime import datetime
import streamlit as st
import sqlite3
import os

from dotenv import load_dotenv
from openai import OpenAI



load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

conn = sqlite3.connect(
    "tasks.db",
    check_same_thread=False
)

cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT,

    priority INTEGER,

    duration INTEGER,

    deadline TEXT,

    completed INTEGER DEFAULT 0

)
""")

conn.commit()

def add_task(title, priority, duration, deadline):

    cursor.execute(
        """
        INSERT INTO tasks
        (title, priority, duration, deadline)

        VALUES (?, ?, ?, ?)
        """,

        (
            title,
            priority,
            duration,
            deadline
        )
    )

    conn.commit()



def get_tasks():

    cursor.execute(
        """
        SELECT *

        FROM tasks

        WHERE completed = 0

        ORDER BY priority DESC
        """
    )

    return cursor.fetchall()




def check_deadlines():

    cursor.execute(
        """
        SELECT title, deadline

        FROM tasks

        WHERE completed = 0
        """
    )


    tasks = cursor.fetchall()


    alerts = []


    now = datetime.now()


    for title, deadline in tasks:


        try:

            task_time = datetime.strptime(
                deadline,
                "%Y-%m-%d %H:%M"
            )


            if now >= task_time:

                alerts.append(title)



        except ValueError:

            pass



    return alerts


def parse_task_with_ai(text):


    response = client.chat.completions.create(

        model="gpt-4.1",

        messages=[

            {
                "role": "system",

                "content":
                "You are a task extraction assistant."
            },


            {
                "role": "user",

                "content": text
            }

        ]
    )


    return response.choices[0].message.content


st.set_page_config(
    page_title="AI Task Manager",
    layout="wide"
)



st.title(
    "🤖 AI Time Management Agent"
)



# Refresh every 10 seconds

st_autorefresh(

    interval=10000,

    key="task_refresh"

)


alerts = check_deadlines()


if alerts:

    for alert in alerts:

        st.error(
            f"🚨 Deadline reached: {alert}"
        )

else:

    st.success(
        "✅ No overdue tasks"
    )


st.header(
    "➕ Add Task"
)


title = st.text_input(
    "Task Name"
)


priority = st.slider(

    "Priority",

    1,

    10,

    5

)


duration = st.number_input(

    "Duration (minutes)",

    min_value=1,

    max_value=1000,

    value=30

)


deadline = st.text_input(

    "Deadline (YYYY-MM-DD HH:MM)"

)



if st.button("Add Task"):


    if title and deadline:


        add_task(

            title,

            priority,

            duration,

            deadline

        )


        st.success(
            "Task added successfully"
        )


    else:

        st.warning(
            "Please enter task name and deadline"
        )


st.header(
    "📋 Current Tasks"
)



tasks = get_tasks()



if tasks:


    for task in tasks:


        st.write(
            task
        )


else:


    st.info(
        "No tasks available"
    )




st.header(
    "🧠 AI Task Parser"
)



user_text = st.text_area(

    "Describe your tasks"

)



if st.button("Parse Tasks"):


    if user_text:


        result = parse_task_with_ai(
            user_text
        )


        st.write(
            result
        )


    else:

        st.warning(
            "Enter some text first"
        )