# Student Management System

A Flask API and command-line client for managing students. Student records are
stored in SQLite and receive stable, server-generated IDs.

## Run locally

```powershell
python -m pip install -r requirements.txt
python app.py
```

By default, the database is `students.db` in the project directory. Set
`STUDENT_DATABASE` to use a different file.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/students` | List students |
| `GET` | `/students?search=ali` | Search names, case-insensitively |
| `POST` | `/students` | Add a student; JSON must contain a non-empty `name` |
| `PUT` | `/students/<id>` | Replace a student's data |
| `DELETE` | `/students/<id>` | Delete a student |
| `GET` | `/health` | Report API health for monitoring and container checks |

Example:

```powershell
curl.exe -X POST http://127.0.0.1:5000/students `
  -H "Content-Type: application/json" `
  -d '{"name":"Ali","course":"Computer Science"}'
```

The CLI accepts server-generated student IDs for update and delete:

```powershell
python student_cli.py list --search Ali
python student_cli.py add --data '{"name":"Ali","course":"Computer Science"}'
python student_cli.py update 1 --data '{"name":"Ali Khan","course":"Computer Science"}'
python student_cli.py delete 1
```

## Run with Docker Compose

```powershell
docker compose up --build -d
```

Compose stores the SQLite database in the named `student_data` volume, so it
survives container recreation.

## Test

```powershell
python -m pytest -q
```