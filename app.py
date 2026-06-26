import sqlite3
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

conn = sqlite3.connect("tasks.db")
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


def parse_task_with_ai(user_input):
    prompt = f"""
    Extract tasks from this text and return:

    Task Name
    Priority (1-10)
    Duration in minutes
    Deadline

    Text:
    {user_input}
    """

    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {
                "role": "system",
                "content": "You are a task extraction assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


def add_task(title, priority, duration, deadline):
    cursor.execute(
        """
        INSERT INTO tasks
        (title, priority, duration, deadline)
        VALUES (?, ?, ?, ?)
        """,
        (title, priority, duration, deadline)
    )
    conn.commit()


def get_tasks():
    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE completed = 0
        ORDER BY priority DESC
    """)
    return cursor.fetchall()


def complete_task(task_id):
    cursor.execute(
        "UPDATE tasks SET completed=1 WHERE id=?",
        (task_id,)
    )
    conn.commit()



def generate_schedule():
    tasks = get_tasks()

    current_time = datetime.strptime("09:00", "%H:%M")

    print("\nDAILY PLAN")
    print("=" * 40)

    for task in tasks:
        task_id, title, priority, duration, deadline, completed = task

        start = current_time
        end = current_time + timedelta(minutes=duration)

        print(
            f"{start.strftime('%H:%M')} - "
            f"{end.strftime('%H:%M')} | "
            f"{title}"
        )

        current_time = end + timedelta(minutes=15)



def daily_report():

    cursor.execute("""
        SELECT COUNT(*)
        FROM tasks
    """)
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM tasks
        WHERE completed=1
    """)
    completed = cursor.fetchone()[0]

    if total == 0:
        score = 0
    else:
        score = round((completed / total) * 100)

    print("\nDAILY REPORT")
    print("=" * 30)
    print(f"Total Tasks: {total}")
    print(f"Completed: {completed}")
    print(f"Productivity Score: {score}%")


while True:

    print("\nTIME MANAGEMENT AGENT")
    print("1. Add Task")
    print("2. View Tasks")
    print("3. Generate Schedule")
    print("4. Complete Task")
    print("5. AI Parse Tasks")
    print("6. Daily Report")
    print("7. Exit")

    choice = input("Select: ")

    if choice == "1":

        title = input("Task: ")
        priority = int(input("Priority (1-10): "))
        duration = int(input("Duration (minutes): "))
        deadline = input("Deadline: ")

        add_task(
            title,
            priority,
            duration,
            deadline
        )

        print("Task added.")

    elif choice == "2":

        tasks = get_tasks()

        for task in tasks:
            print(task)

    elif choice == "3":

        generate_schedule()

    elif choice == "4":

        task_id = int(input("Task ID: "))
        complete_task(task_id)

        print("Task completed.")

    elif choice == "5":

        text = input(
            "Describe your tasks: "
        )

        result = parse_task_with_ai(text)

        print("\nAI OUTPUT")
        print(result)

    elif choice == "6":

        daily_report()

    elif choice == "7":

        break

conn.close()

def check_deadlines():

    cursor.execute("""
    SELECT title, deadline
    FROM tasks
    WHERE completed=0
    """)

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


        except:
            pass


    return alerts