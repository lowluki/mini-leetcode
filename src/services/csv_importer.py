import csv
from src.database.connection import get_connection
from src.database.tasks import import_task
from src.database.attempts import add_attempt

def import_csv(file):
    with open(file, "r", encoding="utf-8-sig") as f:
        csv_reader = csv.DictReader(f)
        if csv_reader.fieldnames is None:
            raise ValueError("CSV file is empty.")
        if "name" not in csv_reader.fieldnames or "description" not in csv_reader.fieldnames:  
            raise ValueError("CSV file must contain 'name' and 'description' columns.")
        with get_connection() as connection:
            errors_list = []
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
                            add_attempt(connection, task_id)
                            if already_exists:
                                counter_already_exists += 1
                            else:
                                counter_new_task += 1
                    except ValueError as e:
                        error_info = {"line": number + 1, "error": str(e)}
                        errors_list.append(error_info)
                dict_of_import["errors"] = errors_list
                dict_of_import["counter_already_exists"] = counter_already_exists
                dict_of_import["counter_new_task"] = counter_new_task
    return dict_of_import 