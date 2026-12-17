import pytest
from app import app


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["DATABASE"] = str(tmp_path / "students.db")
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_add_student(client):
    response = client.post("/students", json={"name": "Ali"})
    assert response.status_code == 201
    assert response.json["student"]["name"] == "Ali"
    assert response.json["student"]["id"] == 1


def test_get_students(client):
    client.post("/students", json={"name": "Sara"})
    response = client.get("/students")
    assert response.status_code == 200
    assert response.json == [{"id": 1, "name": "Sara"}]


def test_search_students_by_name(client):
    client.post("/students", json={"name": "Sara"})
    client.post("/students", json={"name": "Ahmed"})

    response = client.get("/students?search=ar")

    assert response.status_code == 200
    assert [student["name"] for student in response.json] == ["Sara"]


def test_reject_student_without_name(client):
    response = client.post("/students", json={"email": "ali@example.com"})

    assert response.status_code == 400
    assert response.json == {"error": "A non-empty name is required."}


def test_update_and_delete_use_stable_student_ids(client):
    student_id = client.post("/students", json={"name": "Ali"}).json["student"]["id"]
    client.post("/students", json={"name": "Sara"})

    update_response = client.put(
        f"/students/{student_id}", json={"name": "Ali Khan"}
    )
    delete_response = client.delete(f"/students/{student_id}")
    remaining_students = client.get("/students").json

    assert update_response.status_code == 200
    assert update_response.json["student"] == {"id": student_id, "name": "Ali Khan"}
    assert delete_response.status_code == 200
    assert remaining_students == [{"id": 2, "name": "Sara"}]


def test_student_records_persist_between_requests(client):
    client.post("/students", json={"name": "Ahmed"})

    response = client.get("/students")

    assert response.json == [{"id": 1, "name": "Ahmed"}]