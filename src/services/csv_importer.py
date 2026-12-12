import csv
from src.database.connection import get_connection
from src.database.tasks import get_task, import_task
from src.database.attempts import get_attempt

def import_csv(file):
    with open(file, "r", encoding="utf-8-sig") as f:
        csv_reader = csv.DictReader(f)
        if "name" not in csv_reader.fieldnames or "description" not in csv_reader.fieldnames:  
            raise ValueError("CSV file must contain 'name' and 'description' columns.")
        with get_connection() as connection:
            error_list = []
            counter_already_exists = 0
            counter_new_task = 0
            dict_of_import = {}
            with connection.transaction():
                for number, task in enumerate(csv_reader, start=1):
                    try:
                        with connection.transaction():
                            if task["name"] is None or task["description"] is None or task["name"].strip() == "" or task["description"].strip() == "":
                                raise ValueError("Task name and description cannot be empty.")
                            normalized_name = task["name"].strip().lower()
                            task_id, already_exists = import_task(connection, task["name"], normalized_name, task["description"])
                            get_attempt(connection, task_id)
                            if already_exists:
                                counter_already_exists += 1
                            else:
                                counter_new_task += 1
                    except Exception:
                        error_list.append(number)
                dict_of_import["errors"] = error_list
                dict_of_import["counter_already_exists"] = counter_already_exists
                dict_of_import["counter_new_task"] = counter_new_task
    return dict_of_import 