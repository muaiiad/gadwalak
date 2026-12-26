import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Config, get_config
from app.main import app

SCHEMA = Path(__file__).parent / "schema.sql"

SEED = """
    INSERT INTO students (seat_number, full_name, level, department)
    VALUES (2000000001, 'Test Student', 'Level 3', 'Computer Science');

    INSERT INTO course (course_id, course_name, course_code)
    VALUES (1, 'Software Testing', 'CS101');

    INSERT INTO enrollment (enrollment_id, seat_number, course_id)
    VALUES (1, 2000000001, 1);

    INSERT INTO exam_session (session_id, exam_type, course_id, scheduled_time, duration, department)
    VALUES (1, 'final', 1, '2027-01-10 09:00', 120, 'Computer Science');

    INSERT INTO exam_location (exam_location_id, session_id, location)
    VALUES (1, 1, 'Hall A');

    INSERT INTO student_exam_assignment (assignment_id, enrollment_id, exam_location_id)
    VALUES (1, 1, 1);
"""


@pytest.fixture
def db_path(tmp_path):
    """An empty, temporary database file."""
    path = tmp_path / "test.db"
    path.touch()
    return path


@pytest.fixture
def client(db_path):
    """A test client whose app uses the temporary database."""
    config = Config(db_path=str(db_path), debug=False, log_level="INFO", cors_origins=[])

    app.dependency_overrides[get_config] = lambda: config
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def seeded_client(client, db_path):
    """A test client whose database holds one student with one exam."""
    connection = sqlite3.connect(db_path)
    connection.executescript(SCHEMA.read_text() + SEED)
    connection.close()
    return client


def test_returns_student_schedule(seeded_client):
    response = seeded_client.get("/api/get/2000000001")

    assert response.status_code == 200
    assert response.json() == {
        "student": {
            "id": 2000000001,
            "full_name": "Test Student",
            "level": "Level 3",
            "department": "Computer Science",
        },
        "courses": [
            {"course_name": "Software Testing", "course_code": "CS101"},
        ],
        "schedule": [
            {
                "course_name": "Software Testing",
                "course_code": "CS101",
                "scheduled_time": "2027-01-10 09:00",
                "duration": 120,
                "location": "Hall A",
            },
        ],
    }


def test_unknown_seat_number_is_not_found(seeded_client):
    response = seeded_client.get("/api/get/2000000002")

    assert response.status_code == 404
    assert response.json() == {"detail": "No student was found for this seat number."}


@pytest.mark.parametrize(
    "seat_number",
    [
        pytest.param("1999170231", id="wrong-prefix"),
        pytest.param("202317046", id="too-short"),
        pytest.param("202317046111", id="too-long"),
    ],
)
def test_invalid_seat_number_is_rejected(client, seat_number):
    response = client.get(f"/api/get/{seat_number}")

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid seat number."}
