import psycopg
from dotenv import load_dotenv
import os
import csv

with open("leetcode_tasks.csv", "r", encoding="utf-8-sig") as file:
    csv_reader = csv.DictReader(file)

    load_dotenv()

    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")

    with psycopg.connect(
        dbname=db_name,
        user=db_user,
        host=db_host,
        password=db_password,
        port=db_port
    ) as connection:
        
        error_list = []
        with connection.transaction():
            for number, task in enumerate(csv_reader, start=1):
                try:
                    with connection.transaction():
                        with connection.cursor() as cursor:
                            normalized_name = task["name"].strip().lower()
                            cursor.execute(
                                """INSERT INTO tasks(name, normalized_name, description) VALUES (%s, %s, %s) 
                                ON CONFLICT (normalized_name) DO NOTHING
                                RETURNING id""",
                                (task["name"], normalized_name, task["description"])
                                )
                            result = cursor.fetchone()
                            if result is None:
                                cursor.execute(
                                    """SELECT id FROM tasks
                                    WHERE normalized_name = %s
                                    """,
                                    (normalized_name,))
                                task_id = cursor.fetchone()[0]
                                print("Task already exists")
                            else:
                                task_id = result[0]
                                
                            cursor.execute(
                                "INSERT INTO attempts(task_id, difficulty, is_successful) VALUES (%s, %s, %s)",
                                (task_id,"easy", True)
                                )
                except Exception as error:
                    error_list.append(number)
                    print(f"Import failed: {error}, task number {number} couldn't be added")
            print(f"List of tasks that had an error: {error_list}")
                
                    
                    