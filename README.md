# CodeCraftHub

A simple Flask-based learning tracker for developer courses.

## Setup

1. Create and activate a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the API:
   ```bash
   python app.py
   ```

The API runs by default on `http://127.0.0.1:5000`.

## Endpoints

- `POST /api/courses`
  - Create a new course
- `GET /api/courses`
  - List all courses
- `GET /api/courses/<id>`
  - Get a single course by ID
- `PUT /api/courses/<id>`
  - Update an existing course
- `DELETE /api/courses/<id>`
  - Delete a course

## Example Requests

### Create a course

```bash
curl -X POST http://127.0.0.1:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Flask Basics",
    "description": "Learn Flask routing and APIs",
    "target_date": "2026-06-30",
    "status": "Not Started"
  }'
```

### Get all courses

```bash
curl http://127.0.0.1:5000/api/courses
```

### Get a specific course

```bash
curl http://127.0.0.1:5000/api/courses/1
```

### Update a course

```bash
curl -X PUT http://127.0.0.1:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Flask Basics",
    "description": "Learn Flask routing, APIs, and JSON storage",
    "target_date": "2026-07-15",
    "status": "In Progress"
  }'
```

### Delete a course

```bash
curl -X DELETE http://127.0.0.1:5000/api/courses/1
```

## Data Storage

The app stores course data in `courses.json` automatically. If the file does not exist, the app will create it when the first request runs.

## Status Values

Valid values for `status` are:

- `Not Started`
- `In Progress`
- `Completed`
