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

UNSET = object()

def edit_attempt(connection, attempt_id, difficulty=UNSET, is_successful=UNSET):
    updates = []
    values = []
    if difficulty is not UNSET:
        updates.append("difficulty = %s")
        values.append(difficulty)
    if is_successful is not UNSET:
        updates.append("is_successful = %s")
        values.append(is_successful)
    if not updates:
        return False
    values.append(attempt_id)
    with connection.cursor() as cursor:
        cursor.execute(
            f"UPDATE attempts SET {', '.join(updates)} WHERE id = %s",
            values
        )
        return cursor.rowcount > 0