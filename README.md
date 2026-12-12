# Python Mini LeetCode

A Python application for tracking LeetCode problem-solving attempts.

The goal of this project is to build an application that allows users to import coding problems from a CSV file, store them in a PostgreSQL database, and track their solving history.

## Project Goals

- Import LeetCode problems from CSV files.
- Store problems and their attempts in a PostgreSQL database.
- Prevent duplicate problems from being added.
- Retrieve all stored problems.
- Display the solving history of a selected problem.
- Build a graphical user interface using PySide in a future development stage.

## Tech Stack

- **Python 3.14**
- **PostgreSQL 18**
- **Psycopg 3** – PostgreSQL database connection
- **python-dotenv** – environment variable management
- **CSV** – importing problem data
- **Git & GitHub** – version control

## Project Structure

```text
mini-leetcode/
├── database/
│   └── schema.sql
├── src/
│   ├── database/
│   │   ├── connection.py
│   │   ├── tasks.py
│   │   └── attempts.py
│   ├── services/
│   │   └── csv_importer.py
│   └── main.py
├── leetcode_tasks.csv
├── .env
├── .gitignore
└── .venv/
```

## Database Design

The application uses a PostgreSQL database with two main tables.

### Tasks

Stores coding problems imported from CSV files.

| Column | Description |
|---|---|
| id | Unique problem identifier |
| name | Problem name |
| normalized_name | Normalized name used to prevent duplicates |
| description | Problem description |

### Attempts

Stores individual attempts associated with coding problems.

| Column | Description |
|---|---|
| id | Unique attempt identifier |
| task_id | Reference to the associated problem |
| difficulty | Problem difficulty: easy, medium or hard |
| is_successful | Indicates whether the problem was solved |
| created_at | Attempt creation timestamp |

Each attempt is linked to a problem through a foreign key.

## CSV Import

The application accepts CSV files containing two required columns:

- `name`
- `description`

During import:
1. Problem names are normalized using whitespace removal and lowercase conversion.
2. New problems are inserted into the database.
3. Duplicate problems are detected using `normalized_name`.
4. An attempt record is created for each successfully imported row.
5. Difficulty and success status are initially left undefined.

## Configuration

Create a `.env` file in the project root and configure your PostgreSQL connection:

```env
DB_NAME=mini_leetcode
DB_USER=mini_leetcode_app
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Make sure PostgreSQL is running and the database schema has been initialized using `database/schema.sql`.

## Running the Application

Activate the virtual environment and run the application from the project root:

```bash
python -m src.main
```

## Current Development Status

The project is under active development.

**Implemented:**
- PostgreSQL database schema.
- Python-to-PostgreSQL connection using Psycopg 3.
- CSV import with validation.
- Duplicate problem detection.
- Automatic creation of initial attempt records.
- Retrieving all stored problems.
- Retrieving attempts associated with a specific problem.

**Planned:**
- Interactive problem selection.
- Improved user interaction during CSV import.
- Graphical user interface using PySide.
- Further improvements to attempt tracking and application structure.

## Project Purpose

This project is being developed as a practical way to improve Python backend development skills, database integration, SQL, and application architecture.