def add_attempt(connection, task_id, difficulty=None, is_successful=None):
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO attempts(task_id, difficulty, is_successful) VALUES (%s, %s, %s)",
            (task_id, difficulty, is_successful)
            )
def get_attempts(connection, task_id):
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT id, task_id, difficulty, is_successful, created_at FROM attempts 
            WHERE task_id = %s
            ORDER BY created_at ASC""",
            (task_id,)
        )
        attempts = cursor.fetchall()
    return attempts