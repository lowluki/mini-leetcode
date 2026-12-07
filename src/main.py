from src.services.csv_importer import import_csv

dict_of_info =import_csv("leetcode_tasks.csv")
print(f"List of tasks that had an error: {len(dict_of_info['errors'])}")
print(f"Tasks already existing: {dict_of_info['counter_already_exists']}")
print(f"New tasks: {dict_of_info['counter_new_task']}")

