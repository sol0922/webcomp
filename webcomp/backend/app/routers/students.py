import re

STUDENTS_DB = []
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_student_data(data):
    name = data.get("name")
    email = data.get("email")
    enrolled_course = data.get("enrolled_course")

    if not name or not email or not enrolled_course:
        return False, "Missing required fields."

    if not EMAIL_REGEX.match(email):
        return False, "Invalid email address."

    if any(student["email"] == email for student in STUDENTS_DB):
        return False, "This email is already registered."

    return True, ""


def register_student(data):
    valid, error = validate_student_data(data)
    if not valid:
        return None, error

    new_student = {
        "id": len(STUDENTS_DB) + 1,
        "name": data["name"],
        "email": data["email"],
        "enrolled_course": data["enrolled_course"],
    }

    STUDENTS_DB.append(new_student)
    return new_student, ""


def authenticate_student(data):
    email = data.get("email")
    if not email:
        return None, "Email is required."

    for student in STUDENTS_DB:
        if student["email"] == email:
            return student, ""

    return None, "No student account found for that email."


def list_students():
    return STUDENTS_DB
