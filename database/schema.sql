
-- Custom ENUM type
CREATE TYPE difficulty AS ENUM ('easy', 'medium', 'hard');


-- Tasks table
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL UNIQUE,
    description TEXT
);


-- Attempts table
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE RESTRICT,
    difficulty difficulty NOT NULL,
    is_successful BOOLEAN,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);