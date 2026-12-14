def import_task(connection, name, normalized_name, description):
    with connection.cursor() as cursor:
        cursor.execute(
            """INSERT INTO tasks(name, normalized_name, description) VALUES (%s, %s, %s) 
            ON CONFLICT (normalized_name) DO NOTHING
            RETURNING id""",
            (name, normalized_name, description)
        )
        result = cursor.fetchone()
        if result is None:
            cursor.execute(
                """SELECT id FROM tasks
                WHERE normalized_name = %s
                """,
                (normalized_name,)
            )
            task_id = cursor.fetchone()[0]
            already_exists = True
        else:
            task_id = result[0]
            already_exists = False
    return task_id, already_exists
def get_tasks(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT id, name, description FROM tasks
            ORDER BY id ASC"""
        )
        tasks = cursor.fetchall()
    return tasks
def get_task(connection, task_id):
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT id, name, description FROM tasks
            WHERE id = %s""",
            (task_id,)
        )
        task = cursor.fetchone()
    return task 