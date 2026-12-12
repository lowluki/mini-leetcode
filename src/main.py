from src.services.csv_importer import import_csv
from src.database.tasks import get_tasks
from src.database.tasks import get_task
from src.database.attempts import get_attempts
from src.database.connection import get_connection
from psycopg import OperationalError

# try:
#     dict_of_info = import_csv("leetcode_tasks.csv")
#     print(f"List of tasks that had an error: {len(dict_of_info['errors'])}")
#     print(f"Tasks already existing: {dict_of_info['counter_already_exists']}")
#     print(f"New tasks: {dict_of_info['counter_new_task']}")
# except ValueError as e:
#     print(f"Error: {e}")
# except FileNotFoundError:
#     print("Error: CSV file not found.")
# except OperationalError as e:
#     print(f"Database error: {e}")

with get_connection() as connection:
    tasks = get_tasks(connection)
    print("List of tasks in the database:")
    for task in tasks:
        print(f"ID: {task[0]}, Name: {task[1]}, Description: {task[2]}")
    attempts = get_attempts(connection, 1)
    print("List of attempts for task ID 1:")
    for attempt in attempts:
        print(f"ID: {attempt[0]}, Task ID: {attempt[1]}, Difficulty: {attempt[2]}, Is Successful: {attempt[3]}, Created At: {attempt[4]}")
        