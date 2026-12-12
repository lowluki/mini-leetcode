from src.services.csv_importer import import_csv
from psycopg import OperationalError

try:
    dict_of_info = import_csv("leetcode_tasks.csv")
    print(f"List of tasks that had an error: {len(dict_of_info['errors'])}")
    print(f"Tasks already existing: {dict_of_info['counter_already_exists']}")
    print(f"New tasks: {dict_of_info['counter_new_task']}")
except ValueError as e:
    print(f"Error: {e}")
except FileNotFoundError:
    print("Error: CSV file not found.")
except OperationalError as e:
    print(f"Database error: {e}")