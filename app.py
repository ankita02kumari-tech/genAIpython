import json
import os
from datetime import datetime
from flask import Flask, jsonify, request, abort

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "courses.json")
VALID_STATUSES = {"Not Started", "In Progress", "Completed"}


def _ensure_data_file_exists():
    """Create the courses JSON file automatically if it does not exist."""
    if not os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2)
        except OSError:
            abort(500, description="Unable to create courses storage file.")


def load_courses():
    """Load all courses from the JSON file."""
    _ensure_data_file_exists()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        abort(500, description="Unable to read courses storage file.")


def save_courses(courses):
    """Save the latest list of courses back to the JSON file."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(courses, f, indent=2)
    except OSError:
        abort(500, description="Unable to write courses storage file.")


def _validate_course_payload(payload, require_all_fields=True):
    """Validate incoming course data for create and update operations."""
    if not isinstance(payload, dict):
        abort(400, description="Request body must be a JSON object.")

    name = payload.get("name")
    description = payload.get("description")
    target_date = payload.get("target_date")
    status = payload.get("status")

    if require_all_fields:
        missing_fields = [
            field for field in ["name", "description", "target_date", "status"]
            if not payload.get(field)
        ]
        if missing_fields:
            abort(400, description=f"Missing required fields: {', '.join(missing_fields)}")

    if name is not None and not isinstance(name, str):
        abort(400, description="Field 'name' must be a string.")
    if description is not None and not isinstance(description, str):
        abort(400, description="Field 'description' must be a string.")
    if target_date is not None:
        if not isinstance(target_date, str):
            abort(400, description="Field 'target_date' must be a string in YYYY-MM-DD format.")
        try:
            datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError:
            abort(400, description="Field 'target_date' must use format YYYY-MM-DD.")
    if status is not None:
        if status not in VALID_STATUSES:
            abort(400, description=f"Invalid status. Valid values are: {', '.join(sorted(VALID_STATUSES))}.")

    return {
        "name": name,
        "description": description,
        "target_date": target_date,
        "status": status,
    }


def _find_course(course_id):
    """Find a course by its ID, or return 404 if missing."""
    courses = load_courses()
    for course in courses:
        if course.get("id") == course_id:
            return course
    abort(404, description=f"Course with id {course_id} not found.")


def _get_next_id(courses):
    """Get the next course ID, starting at 1."""
    if not courses:
        return 1
    return max(course.get("id", 0) for course in courses) + 1


@app.route("/api/courses", methods=["POST"])
def create_course():
    """Create a new course and save it to the JSON file."""
    payload = request.get_json(silent=True)
    validated = _validate_course_payload(payload, require_all_fields=True)

    courses = load_courses()
    new_course = {
        "id": _get_next_id(courses),
        "name": validated["name"],
        "description": validated["description"],
        "target_date": validated["target_date"],
        "status": validated["status"],
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    courses.append(new_course)
    save_courses(courses)
    return jsonify(new_course), 201


@app.route("/api/courses", methods=["GET"])
def list_courses():
    """Return all courses stored in the JSON file."""
    return jsonify(load_courses()), 200


@app.route("/api/courses/stats", methods=["GET"])
def get_course_stats():
    """Return statistics about courses."""
    courses = load_courses()
    total = len(courses)
    status_counts = {"Not Started": 0, "In Progress": 0, "Completed": 0}
    for course in courses:
        status = course.get("status")
        if status in status_counts:
            status_counts[status] += 1
    return jsonify({"total_courses": total, "status_counts": status_counts}), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """Return a single course by its ID."""
    return jsonify(_find_course(course_id)), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """Update an existing course."""
    payload = request.get_json(silent=True)
    validated = _validate_course_payload(payload, require_all_fields=True)

    courses = load_courses()
    for index, course in enumerate(courses):
        if course.get("id") == course_id:
            updated_course = {
                "id": course_id,
                "name": validated["name"],
                "description": validated["description"],
                "target_date": validated["target_date"],
                "status": validated["status"],
                "created_at": course.get("created_at"),
            }
            courses[index] = updated_course
            save_courses(courses)
            return jsonify(updated_course), 200

    abort(404, description=f"Course with id {course_id} not found.")


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """Delete a course by ID."""
    courses = load_courses()
    filtered = [course for course in courses if course.get("id") != course_id]
    if len(filtered) == len(courses):
        abort(404, description=f"Course with id {course_id} not found.")
    save_courses(filtered)
    return jsonify({"message": f"Course {course_id} deleted."}), 200


@app.errorhandler(400)
def handle_bad_request(error):
    """Return a JSON response for 400 errors."""
    return jsonify({"error": "Bad Request", "message": error.description}), 400


@app.errorhandler(404)
def handle_not_found(error):
    """Return a JSON response for 404 errors."""
    return jsonify({"error": "Not Found", "message": error.description}), 404


@app.errorhandler(500)
def handle_server_error(error):
    """Return a JSON response for 500 server errors."""
    return jsonify({"error": "Server Error", "message": error.description}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
