CREATE TABLE students (
    seat_number  INTEGER PRIMARY KEY,
    full_name    TEXT NOT NULL,
    level        TEXT NOT NULL,
    department   TEXT NOT NULL
);

CREATE TABLE course (
    course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name  TEXT NOT NULL,
    course_code  TEXT NOT NULL UNIQUE           -- implicit index
);

CREATE TABLE enrollment (
    enrollment_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    seat_number    INTEGER NOT NULL,
    course_id      INTEGER NOT NULL,
    student_index  INTEGER,
    UNIQUE (seat_number, course_id),            -- covers seat_number lookups
    FOREIGN KEY (seat_number) REFERENCES students(seat_number) ON DELETE CASCADE,
    FOREIGN KEY (course_id)   REFERENCES course(course_id)     ON DELETE CASCADE
);

CREATE TABLE exam_session (
    session_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_type       TEXT NOT NULL CHECK (exam_type IN ('midterm','final','practical')),
    course_id       INTEGER NOT NULL,
    scheduled_time  DATETIME,                   -- nullable: filled later
    duration        INTEGER,                    -- minutes, nullable: filled later
    department      TEXT NOT NULL,
    UNIQUE (course_id, exam_type, department),  -- covers get_session_id + practical lookup
    FOREIGN KEY (course_id) REFERENCES course(course_id) ON DELETE CASCADE
);

CREATE TABLE exam_location (
    exam_location_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id           INTEGER NOT NULL,
    location             TEXT NOT NULL,
    student_range_start  INTEGER,
    student_range_end    INTEGER,
    UNIQUE (session_id, location),              -- covers get_or_create_exam_location
    FOREIGN KEY (session_id) REFERENCES exam_session(session_id) ON DELETE CASCADE
);

CREATE TABLE student_exam_assignment (
    assignment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id     INTEGER NOT NULL,
    exam_location_id  INTEGER NOT NULL,
    UNIQUE (enrollment_id, exam_location_id),   -- makes INSERT OR IGNORE meaningful
    FOREIGN KEY (enrollment_id)    REFERENCES enrollment(enrollment_id)       ON DELETE CASCADE,
    FOREIGN KEY (exam_location_id) REFERENCES exam_location(exam_location_id) ON DELETE CASCADE
);
