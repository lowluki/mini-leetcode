import csv
from src.database.connection import get_connection
from src.database.tasks import get_task
from src.database.attempts import get_attempt

def import_csv(file):
    with open(file, "r", encoding="utf-8-sig") as f:
        csv_reader = csv.DictReader(f)
        with get_connection() as connection:
            error_list = []
            with connection.transaction():
                for number, task in enumerate(csv_reader, start=1):
                    try:
                        with connection.transaction():
                            normalized_name = task["name"].strip().lower()
                            task_id, already_exists = get_task(connection, task["name"], normalized_name, task["description"])
                            get_attempt(connection, task_id)
                    except Exception as error:
                        error_list.append(number)
                        print(f"Import failed: {error}, task number {number} couldn't be added")
                print(f"List of tasks that had an error: {error_list}")