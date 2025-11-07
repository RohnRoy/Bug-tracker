# API Response Structure Documentation

## Overview

All API endpoints in the Bug Knowledge System follow a standardized response structure for consistency, better error handling, and improved developer experience.

## Response Types

### 1. Success Response

Used for successful operations that return data.

**Structure:**
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    // Response data object
  },
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/endpoint"
}
```

**Example:**
```json
{
  "success": true,
  "message": "Bug retrieved successfully",
  "data": {
    "bug_id": 1,
    "title": "Application crash",
    "description": "...",
    "status": "open"
  },
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/bugs/1"
}
```

### 2. Error Response

Used for error conditions (validation errors, not found, unauthorized, etc.).

**Structure:**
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
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/endpoint",
  "status_code": 400
}
```

**Example:**
```json
{
  "success": false,
  "message": "Validation error",
  "errors": [
    {
      "field": "email",
      "message": "Invalid email format",
      "code": "value_error.email"
    },
    {
      "field": "password",
      "message": "Password must be at least 8 characters",
      "code": "value_error.str.min_length"
    }
  ],
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/auth/register",
  "status_code": 422
}
```

### 3. Paginated Response

Used for list endpoints that support pagination.

**Structure:**
```json
{
  "success": true,
  "message": "Request successful",
  "data": [
    // Array of items
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5,
    "has_next": true,
    "has_previous": false
  },
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/bugs"
}
```

**Example:**
```json
{
  "success": true,
  "message": "Bugs retrieved successfully",
  "data": [
    {
      "bug_id": 1,
      "title": "Bug 1",
      ...
    },
    {
      "bug_id": 2,
      "title": "Bug 2",
      ...
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 45,
    "total_pages": 3,
    "has_next": true,
    "has_previous": false
  },
  "timestamp": "2024-01-01T12:00:00.000000",
  "path": "/api/v1/bugs"
}
```

## HTTP Status Codes

The API uses standard HTTP status codes:

| Status Code | Description | Usage |
|------------|-------------|-------|
| 200 | OK | Successful GET, PUT, DELETE requests |
| 201 | Created | Successful POST requests (resource created) |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Authentication required or invalid credentials |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Resource conflict (e.g., duplicate username) |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server error |

## Error Types

### AuthenticationError (401)
Returned when authentication fails or token is invalid.

```json
{
  "success": false,
  "message": "Could not validate credentials",
  "errors": [
    {
      "field": "token",
      "message": "Invalid or expired token",
      "code": null
    }
  ],
  "status_code": 401
}
```

### AuthorizationError (403)
Returned when user lacks required permissions.

```json
{
  "success": false,
  "message": "Not enough permissions",
  "errors": [
    {
      "field": "permissions",
      "message": "Admin access required",
      "code": null
    }
  ],
  "status_code": 403
}
```

### NotFoundError (404)
Returned when requested resource doesn't exist.

```json
{
  "success": false,
  "message": "Bug not found",
  "errors": [
    {
      "field": "bug_id",
      "message": "Bug with ID 999 does not exist",
      "code": null
    }
  ],
  "status_code": 404
}
```

### ConflictError (409)
Returned when resource conflict occurs (e.g., duplicate).

```json
{
  "success": false,
  "message": "Username already registered",
  "errors": [
    {
      "field": "username",
      "message": "This username is already taken",
      "code": null
    }
  ],
  "status_code": 409
}
```

### ValidationError (422)
Returned when request validation fails.

```json
{
  "success": false,
  "message": "Validation error",
  "errors": [
    {
      "field": "body.title",
      "message": "String should have at least 1 character",
      "code": "value_error.str.min_length"
    }
  ],
  "status_code": 422
}
```

## Best Practices

1. **Always check the `success` field** before processing response data
2. **Handle errors appropriately** based on `status_code` and error messages
3. **Use pagination metadata** to implement proper pagination UI
4. **Check error details** in the `errors` array for field-specific validation errors
5. **Use the `path` field** for debugging and logging

## Implementation Notes

- All timestamps are in UTC format (ISO 8601)
- Error messages are human-readable and should be displayed to users
- Field names in error responses correspond to request field names
- The `data` field can be `null` for some success responses (e.g., delete operations)
- Pagination is 1-indexed (first page is page 1, not 0)

