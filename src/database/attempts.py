def get_attempt(connection, task_id, difficulty=None, is_successful=None):
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO attempts(task_id, difficulty, is_successful) VALUES (%s, %s, %s)",
            (task_id, difficulty, is_successful)
            )