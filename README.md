# Bug Knowledge System

A comprehensive bug knowledge system built with FastAPI that facilitates detailed description of new bugs based on previous data and documentation. The system is capable of determining if a bug is a duplicate or has occurred previously, assisting developers in debugging large applications effectively.

## Features

### Core Functionality
- **User Authentication**: JWT-based authentication with user registration and login
- **Bug Submission**: Detailed bug reports with title, description, severity, priority, environment, and reproduction steps
- **Bug Search**: Advanced search with filters (status, severity, priority, tags, dates)
- **Duplicate Detection**: Intelligent duplicate detection using text similarity algorithms
- **Tag System**: Categorize bugs with tags for better organization
- **Subscriptions**: Subscribe to bugs or tags for notifications
- **Reporting & Analytics**: Bug statistics and trends over time
- **User Roles**: Admin and user roles with different access levels

### Additional Features
- RESTful API with automatic OpenAPI/Swagger documentation
- PostgreSQL database with SQLAlchemy ORM
- Database migrations with Alembic
- Secure password hashing with bcrypt
- CORS support for frontend integration

## Project Structure

```
bug-report/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── core/
│   │   ├── config.py           # Configuration settings
│   │   └── security.py         # Authentication and security
│   ├── db/
│   │   ├── database.py         # Database connection
│   │   ├── models.py           # SQLAlchemy models
│   │   └── schemas.py          # Pydantic schemas
│   ├── repositories/
│   │   ├── bugs.py             # Data access layer
│   │   └── tags.py             # Tag repository
│   ├── services/
│   │   ├── duplicates.py       # Duplicate detection service
│   │   └── notifications.py    # Notification service
│   └── routers/
│       ├── auth.py             # Authentication endpoints
│       ├── bugs.py             # Bug endpoints
│       ├── search.py           # Search endpoints
│       ├── tags.py             # Tag endpoints
│       ├── reports.py          # Analytics endpoints
│       └── subscriptions.py    # Subscription endpoints
├── alembic/                    # Database migrations
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Installation

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- pip

### Setup

1. **Clone the repository** (or navigate to the project directory)

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Setup PostgreSQL database**:
```bash
# Create database
createdb bug_report_db

# Or using psql:
psql -U postgres
CREATE DATABASE bug_report_db;
```

5. **Configure environment variables**:
Create a `.env` file in the project root:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/bug_report_db
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=False
ACCESS_TOKEN_EXPIRE_MINUTES=30
SIMILARITY_THRESHOLD=0.8
```

6. **Initialize database migrations**:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

7. **Run the application**:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation will be available at `http://localhost:8000/api/docs`

## API Response Structure

All API endpoints follow a standard response structure for consistency:

### Success Response
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": { ... },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/endpoint"
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error message",
  "errors": [
    {
      "field": "field_name",
      "message": "Detailed error message",
      "code": "error_code"
    }
  ],
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/endpoint",
  "status_code": 400
}
```

### Paginated Response
```json
{
  "success": true,
  "message": "Request successful",
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5,
    "has_next": true,
    "has_previous": false
  },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/endpoint"
}
```

### HTTP Status Codes
- `200 OK` - Successful GET, PUT, DELETE requests
- `201 Created` - Successful POST requests (resource created)
- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource conflict (e.g., duplicate)
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login and get access token
- `GET /api/v1/auth/me` - Get current user information

### Bugs
- `POST /api/v1/bugs/` - Create a new bug
- `GET /api/v1/bugs/{bug_id}` - Get a bug by ID
- `PUT /api/v1/bugs/{bug_id}` - Update a bug
- `DELETE /api/v1/bugs/{bug_id}` - Delete a bug (admin only)
- `GET /api/v1/bugs/` - List all bugs with pagination
- `POST /api/v1/bugs/{bug_id}/check-duplicate` - Check if a bug is duplicate

### Search
- `POST /api/v1/search/bugs` - Advanced bug search
- `GET /api/v1/search/bugs` - Search bugs with query parameters

### Tags
- `POST /api/v1/tags/` - Create a new tag
- `GET /api/v1/tags/` - List all tags
- `GET /api/v1/tags/popular` - Get most popular tags
- `GET /api/v1/tags/{tag_id}` - Get a tag by ID

### Reports
- `GET /api/v1/reports/stats` - Get bug statistics
- `GET /api/v1/reports/trends` - Get bug trends over time

### Subscriptions
- `POST /api/v1/subscriptions/` - Create a subscription
- `GET /api/v1/subscriptions/` - List user subscriptions
- `GET /api/v1/subscriptions/{subscription_id}` - Get subscription by ID
- `DELETE /api/v1/subscriptions/{subscription_id}` - Delete a subscription

## Database Schema

### Users Table
- `user_id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `password_hash`
- `full_name`
- `is_active`
- `role` (admin/user)
- `created_at`
- `updated_at`

### Bugs Table
- `bug_id` (Primary Key)
- `user_id` (Foreign Key)
- `title`
- `description`
- `status` (open/in_progress/resolved/closed/duplicate)
- `severity` (low/medium/high/critical)
- `priority` (low/medium/high/urgent)
- `environment`
- `steps_to_reproduce`
- `expected_behavior`
- `actual_behavior`
- `external_id` (for JIRA/GitHub integration)
- `duplicate_of` (Foreign Key to bugs.bug_id)
- `created_at`
- `updated_at`

### Tags Table
- `tag_id` (Primary Key)
- `tag_name` (Unique)
- `created_at`

### Bug_Tags Table
- `bug_id` (Foreign Key, Primary Key)
- `tag_id` (Foreign Key, Primary Key)

### Subscriptions Table
- `subscription_id` (Primary Key)
- `user_id` (Foreign Key)
- `bug_id` (Foreign Key, nullable)
- `tag_id` (Foreign Key, nullable)
- `notify_on_update`
- `notify_on_duplicate`
- `created_at`

## Usage Examples

### Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "securepassword",
    "full_name": "John Doe"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user_id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "is_active": true,
    "role": "user",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/auth/register"
}
```

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=johndoe&password=securepassword"
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer"
  },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/auth/login"
}
```

### Create a Bug
```bash
curl -X POST "http://localhost:8000/api/v1/bugs/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Application crashes on login",
    "description": "The application crashes when attempting to log in with valid credentials",
    "severity": "high",
    "priority": "urgent",
    "environment": "Production",
    "steps_to_reproduce": "1. Open application\n2. Enter credentials\n3. Click login",
    "expected_behavior": "User should be logged in",
    "actual_behavior": "Application crashes",
    "tag_names": ["authentication", "crash"]
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Bug created successfully",
  "data": {
    "bug_id": 1,
    "title": "Application crashes on login",
    "description": "...",
    "status": "open",
    "severity": "high",
    "priority": "urgent",
    ...
  },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/bugs/"
}
```

### Search Bugs
```bash
curl -X POST "http://localhost:8000/api/v1/search/bugs" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "login",
    "status": "open",
    "severity": "high",
    "page": 1,
    "page_size": 20
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Search completed successfully",
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 50,
    "total_pages": 3,
    "has_next": true,
    "has_previous": false
  },
  "timestamp": "2024-01-01T00:00:00",
  "path": "/api/v1/search/bugs"
}
```

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Database Migrations
```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Configuration

The application can be configured using environment variables or a `.env` file:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: Secret key for JWT tokens (change in production!)
- `DEBUG`: Enable debug mode (True/False)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: JWT token expiration time
- `SIMILARITY_THRESHOLD`: Threshold for duplicate detection (0-1)
- `CORS_ORIGINS`: List of allowed CORS origins

## Security Considerations

1. **Change SECRET_KEY**: Always use a strong, random secret key in production
2. **Use HTTPS**: Always use HTTPS in production
3. **Database Security**: Use strong database passwords and restrict access
4. **Rate Limiting**: Consider adding rate limiting for production
5. **Input Validation**: All inputs are validated using Pydantic schemas

## Future Enhancements

- [ ] Integration with JIRA, GitHub Issues
- [ ] Real-time notifications via WebSocket
- [ ] Email notifications
- [ ] Advanced duplicate detection using ML models
- [ ] Bug attachment/file uploads
- [ ] Comment system for bugs
- [ ] Bug assignment to users
- [ ] Export functionality (CSV, PDF)
- [ ] Advanced analytics and dashboards

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions, please open an issue on the GitHub repository.

