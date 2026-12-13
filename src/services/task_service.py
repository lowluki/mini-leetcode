from src.database.tasks import get_task
from src.database.attempts import get_attempts

def get_task_details(connection, task_id):
    task = get_task(connection, task_id)
    if task is None:
        return None
    attempts = get_attempts(connection, task_id)
    return (task, attempts)
