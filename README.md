# Task Management API

A Flask + MongoDB REST API for a simplified task management system inspired by tools like Trello and Asana.

This project includes:
- JWT-based authentication
- Project management APIs
- Task management APIs
- Task filtering with pagination
- Input validation and consistent error handling
- MongoDB indexes for common query patterns
- Docker support
- OpenAPI documentation
- Postman collection

## Tech Stack
- Python 3.11+
- Flask
- MongoDB
- Flask-JWT-Extended
- Flask-PyMongo

## Repository Structure
```text
.
├── app/
│   ├── routes/
│   ├── services/
│   ├── utils/
│   ├── __init__.py
│   ├── config.py
│   └── extensions.py
├── docs/
│   ├── openapi.yaml
│   └── postman_collection.json
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run.py
└── README.md
```

## Setup and Run Instructions

### 1) Clone or extract the repository
If you received this as a zip file, extract it first.

### 2) Create a virtual environment
On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

On Linux / macOS:
```bash
python -m venv venv
source venv/bin/activate
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

### 4) Configure environment variables
Copy `.env.example` to `.env`.

Example:
```env
FLASK_ENV=development
MONGO_URI=mongodb://localhost:27017/task_management_db
JWT_SECRET_KEY=change-this-secret-key
JWT_ACCESS_TOKEN_EXPIRES_HOURS=24
```

### 5) Run the API
```bash
python run.py
```

Base URL:
```text
http://localhost:5000/api
```

## Run with Docker
Make sure Docker Desktop is running, then:
```bash
docker-compose up --build
```

This starts:
- Flask API on port `5000`
- MongoDB on port `27017`

## Authentication
Protected endpoints require:
```http
Authorization: Bearer <JWT_TOKEN>
```

## API Documentation
You can use either:
- `docs/openapi.yaml`
- `docs/postman_collection.json`

## API Endpoints

### Health
#### `GET /api/health`
Simple health check.

Response:
```json
{
  "success": true,
  "message": "Service is healthy",
  "data": {
    "status": "ok"
  }
}
```

---

### Auth

#### `POST /api/auth/register`
Register a new user.

Request body:
```json
{
  "name": "Ahmad",
  "email": "ahmad@example.com",
  "password": "secret123"
}
```

Success response:
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": "USER_ID",
      "name": "Ahmad",
      "email": "ahmad@example.com",
      "created_at": "2026-04-09T00:00:00+00:00"
    }
  }
}
```

#### `POST /api/auth/login`
Authenticate a user and return a JWT token.

Request body:
```json
{
  "email": "ahmad@example.com",
  "password": "secret123"
}
```

---

### Projects
All endpoints below require authentication.

#### `POST /api/projects`
Create a project.

Request body:
```json
{
  "name": "Task Manager",
  "description": "Backend API project",
  "members": ["USER_ID_1", "USER_ID_2"]
}
```

#### `GET /api/projects`
Retrieve all projects where the authenticated user is a member.

#### `GET /api/projects/{project_id}`
Retrieve a project by ID.

#### `DELETE /api/projects/{project_id}`
Delete a project. Only the project owner can delete it.

---

### Tasks
All endpoints below require authentication.

#### `POST /api/tasks`
Create a task.

Request body:
```json
{
  "title": "Build auth module",
  "description": "Implement registration and login",
  "status": "todo",
  "due_date": "2026-04-15T12:00:00Z",
  "project_id": "PROJECT_ID",
  "assignee": "USER_ID"
}
```

#### `GET /api/tasks/{task_id}`
Retrieve a task by ID.

#### `PUT /api/tasks/{task_id}`
Update a task.

Sample request body:
```json
{
  "status": "in_progress",
  "assignee": "USER_ID"
}
```

#### `DELETE /api/tasks/{task_id}`
Delete a task.

#### `GET /api/tasks`
Filter and list tasks.

Supported query parameters:
- `status`
- `assignee`
- `due_date`
- `project_id`
- `page`
- `limit`

Example:
```http
GET /api/tasks?status=todo&assignee=USER_ID&project_id=PROJECT_ID&page=1&limit=10
```

---

## Error Handling
The API returns JSON responses with appropriate HTTP status codes.

### Common statuses
- `400` Bad Request
- `401` Unauthorized
- `404` Not Found
- `500` Internal Server Error

Example error response:
```json
{
  "success": false,
  "message": "Invalid status. Allowed values: done, in_progress, todo"
}
```

## Database Design Decisions

### 1) `users` collection
Stores application users.

Fields:
- `_id`
- `name`
- `email`
- `password_hash`
- `created_at`

Design notes:
- `email` has a unique index to prevent duplicate accounts.
- Passwords are never stored in plain text.
- `password_hash` is generated using Werkzeug security helpers.

### 2) `projects` collection
Stores project metadata and team membership.

Fields:
- `_id`
- `name`
- `description`
- `owner`
- `members`
- `created_at`

Design notes:
- `owner` stores the user who created the project.
- `members` is an array of user IDs so project membership checks are simple.
- The owner is automatically included in the members list.
- A separate `project_members` collection was not necessary for this simplified scope.

### 3) `tasks` collection
Stores tasks and references the project they belong to.

Fields:
- `_id`
- `title`
- `description`
- `status`
- `due_date`
- `project_id`
- `assignee`
- `created_by`
- `created_at`
- `updated_at`

Design notes:
- `project_id` references the related project.
- `assignee` and `created_by` reference users.
- `status` is limited to `todo`, `in_progress`, and `done`.
- `updated_at` helps track modifications without a separate activity log.

## Indexing Strategy
Indexes were chosen based on expected read patterns.

### Users
- Unique index on `email`

### Projects
- Index on `owner`
- Index on `members`
- Index on `created_at`

### Tasks
- Index on `project_id`
- Index on `assignee`
- Index on `status`
- Index on `due_date`
- Compound index on `(project_id, status, assignee)`

Why this helps:
- Listing a user’s projects uses `members`
- Filtering tasks by project, status, and assignee is a common pattern
- Due-date filtering benefits from a dedicated index

## Postman Usage
1. Open Postman
2. Import `docs/postman_collection.json`
3. Set the collection variable `baseUrl` to:
   ```text
   http://localhost:5000/api
   ```
4. Run `Register` and `Login`
5. Copy the JWT token into the collection variable `token`
6. Use the protected endpoints

## Notes and Assumptions
- Only authenticated users can access project and task endpoints.
- A task assignee must be a member of the related project.
- A user can only view tasks belonging to projects they are a member of.
- Deleting a project also deletes its related tasks.
- Pagination is implemented on the task filtering endpoint.

## Optional Next Improvements
If you want to extend the system further, strong next steps would be:
- activity/audit log collection
- refresh tokens
- role-based permissions inside projects
- automated tests with pytest
- request logging and rate limiting
- Swagger UI route for interactive docs
