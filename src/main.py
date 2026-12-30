from src.services.csv_importer import import_csv
from src.database.tasks import get_tasks
from src.database.connection import get_connection
from src.services.task_service import get_task_details
from psycopg import OperationalError
from PySide6.QtWidgets import QApplication
import sys
from src.ui.main_window import MainWindow
from src.database.attempts import edit_attempt, get_attempts




# try:
#     dict_of_info = import_csv("leetcode_tasks.csv")
#     if not dict_of_info["errors"]:
#         print("CSV import completed successfully.")
#     elif len(dict_of_info["errors"]) > 0 and (dict_of_info["counter_new_task"] > 0 or dict_of_info["counter_already_exists"] > 0):
#         print("CSV import completed with errors:")
#         for error in dict_of_info["errors"]:
#             print(f"Line {error['line']}: {error['error']}")
#     else:
#         print("CSV import failed with errors:")
#         for error in dict_of_info["errors"]:
#             print(f"Line {error['line']}: {error['error']}")

#     print(f"Tasks already existing: {dict_of_info['counter_already_exists']}")
#     print(f"New tasks: {dict_of_info['counter_new_task']}")
# except ValueError as e:
#     print(f"Error: {e}")
# except FileNotFoundError:
#     print("Error: CSV file not found.")
# except OperationalError as e:
#     print(f"Database error: {e}")

# with get_connection() as connection:
#     tasks = get_tasks(connection)
#     print("List of tasks in the database:")
#     for task in tasks:
#         print(f"ID: {task[0]}, Name: {task[1]}, Description: {task[2]}")
#     task_details = get_task_details(connection, 1)
#     if task_details is None:
#         print("Task with ID 1 not found.")
#     else:
#         task, attempts = task_details
#         if not attempts:
#             print("No attempts found for task ID 1.")
#         else:
#             print("List of attempts for task ID 1:")
#             for attempt in attempts:
#                 print(f"ID: {attempt[0]}, Task ID: {attempt[1]}, Difficulty: {attempt[2]}, Is Successful: {attempt[3]}, Created At: {attempt[4]}")

app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())

# with get_connection() as connection:
#     attempts = get_attempts(connection, 1)

#     for attempt in attempts:
#         print(attempt)
#     edit_attempt(connection, 1, difficulty="medium", is_successful=True)
#     attempts = get_attempts(connection, 1)
#     print(attempts)