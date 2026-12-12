import pytest
from app import app

@pytest.fixture
def client():
       app.config['TESTING'] = True
       with app.test_client() as client:
           yield client

def test_add_student(client):
       response = client.post('/students', json={"id": 1, "name": "Ali"})
       assert response.status_code == 201
       assert response.json['student']['name'] == "Ali"

def test_get_students(client):
       client.post('/students', json={"id": 2, "name": "Sara"})
       response = client.get('/students')
       assert response.status_code == 200
       assert len(response.json) >= 1

def test_delete_student(client):
       client.post('/students', json={"id": 3, "name": "Ahmed"})
       response = client.delete('/students/0')
       assert response.status_code == 200
       assert response.json['message'] == "Student deleted"