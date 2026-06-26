import sqlite3
import schedule
import time
from datetime import datetime
from plyer import notification


def check_tasks():

    conn = sqlite3.connect("tasks.db")

    cursor = conn.cursor()


    now = datetime.now()


    cursor.execute("""
    SELECT id,title,deadline
    FROM tasks
    WHERE completed=0
    """)


    tasks = cursor.fetchall()


    for task in tasks:

        task_id,title,deadline = task


        task_time = datetime.strptime(
            deadline,
            "%Y-%m-%d %H:%M"
        )


        if now >= task_time:

            notification.notify(
                title="Task Deadline Reached",
                message=f"{title} is due now!",
                timeout=10
            )


    conn.close()



schedule.every(1).minutes.do(check_tasks)



while True:

    schedule.run_pending()

    time.sleep(1)