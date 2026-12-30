# Python Full-Stack Interview Questions and Answers

This collection covers commonly asked Python, API, database, browser, security,
testing, and deployment topics. The answers are concise starting points; add
examples from your own experience during an interview.

## Python fundamentals

### 1. What are the main differences between a list, tuple, set, and dictionary?

- A `list` is ordered and mutable; duplicates are allowed.
- A `tuple` is ordered and immutable; duplicates are allowed.
- A `set` stores unique hashable values and is useful for membership checks.
- A `dict` maps unique hashable keys to values and preserves insertion order in
  modern Python.

### 2. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks object identity (whether two
references point to the same object). Use `is None` to check for `None`; do
not use `is` as a general substitute for equality.

### 3. Why are mutable default arguments risky?

Default argument expressions are evaluated once when the function is defined.
A mutable default such as a list is then shared across calls:

```python
def append_name(name, names=None):
    if names is None:
        names = []
    names.append(name)
    return names
```

Using `None` and creating the list inside the function avoids unexpected
cross-call state.

### 4. What is a decorator?

A decorator is a callable that wraps another function or class to add behavior
without changing its core body. It is often used for logging, authorization,
timing, caching, and framework route declarations. `functools.wraps` preserves
metadata when writing function decorators.

### 5. What is a generator?

A generator produces values lazily, usually with `yield`. It avoids building
the entire result in memory when the consumer can process one item at a time:

```python
def read_lines(path):
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")
```

### 6. How do exceptions and `finally` work?

`try` contains operations that may fail, `except` handles selected exceptions,
and `finally` runs during normal completion or exception propagation. It is
useful for cleanup such as closing resources. Context managers (`with`) are
usually clearer for files, locks, and database resources.

## Web APIs and backend

### 7. What is REST?

REST is an architectural style for networked resources. In a typical JSON API,
resources have URLs and HTTP methods express actions: `GET` reads, `POST`
creates, `PUT` replaces or updates, and `DELETE` removes. A REST API should
also use meaningful status codes and consistent representations.

### 8. What is the difference between `PUT` and `PATCH`?

`PUT` generally represents replacing a resource (and is intended to be
idempotent). `PATCH` applies a partial modification. API conventions differ,
so clients should follow the contract documented by the service.

### 9. What are common HTTP status codes?

- `200 OK`: request succeeded.
- `201 Created`: resource was created.
- `204 No Content`: request succeeded without a response body.
- `400 Bad Request`: request is malformed or invalid.
- `401 Unauthorized`: authentication is missing or invalid.
- `403 Forbidden`: identity is known but not allowed to perform the action.
- `404 Not Found`: resource does not exist.
- `409 Conflict`: request conflicts with current state, such as a duplicate.
- `422 Unprocessable Content`: request structure or fields fail validation.
- `500 Internal Server Error`: unexpected server failure.
- `503 Service Unavailable`: service or dependency is temporarily unavailable.

### 10. What is request validation, and how can FastAPI provide it?

Request validation checks that incoming data has the expected fields, types,
formats, and constraints before business logic runs. FastAPI uses Pydantic
models to parse and validate request bodies, then returns a structured `422`
response when validation fails.

### 11. When should a FastAPI endpoint use `async def`?

Use `async def` when the code awaits non-blocking asynchronous I/O, such as an
async database driver or async HTTP client. A synchronous `def` route is often
appropriate for blocking libraries; FastAPI runs synchronous path operations
in a worker thread pool. Calling blocking I/O directly inside `async def`
blocks that event loop.

### 12. What is middleware?

Middleware runs around requests and responses. It is commonly used for
request IDs, logging, timing, authentication checks, CORS handling, and
security headers. Middleware should be narrow and should not hide errors or
replace route-level validation.

## Database and security

### 13. What is SQL injection, and how do you prevent it?

SQL injection happens when untrusted input is interpreted as part of a SQL
statement. Use parameterized queries so SQL structure and values remain
separate:

```python
cursor.execute(
    "SELECT id FROM users WHERE email = %s",
    (email,),
)
```

Never build a query by interpolating user-controlled values into the SQL
string. Identifiers that cannot be parameterized should come from a strict
allow-list.

### 14. What is a database index?

An index is an auxiliary structure that can speed up lookups, joins, and
ordering for selected columns. It costs storage and can slow inserts,
updates, and deletes because the index must also be maintained. Add indexes
based on query patterns and verify their benefit with query plans.

### 15. What does a unique constraint do?

A unique constraint prevents duplicate values (or duplicate combinations of
columns) in a table. It is the reliable database-level way to enforce
uniqueness even when multiple requests arrive concurrently. Application-side
checks can improve messages but cannot replace the constraint.

### 16. What is a database transaction?

A transaction groups operations so they commit or roll back together. The
ACID properties are atomicity, consistency, isolation, and durability. Use a
transaction when a logical operation spans multiple database changes that
must remain consistent.

### 17. How should passwords be stored?

Passwords should be processed with a dedicated, slow password-hashing
algorithm such as Argon2id, bcrypt, or scrypt, using a unique salt per
password. Do not store plaintext passwords or reversible encryption as a
substitute for hashing. Use a maintained library and tune parameters for the
deployment environment.

### 18. What is the difference between authentication and authorization?

Authentication determines who a user is. Authorization determines what that
identified user may do. An authenticated user is not automatically allowed to
access every resource.

### 19. What is CORS?

Cross-Origin Resource Sharing is a browser security mechanism that lets a
server declare which other origins may read its responses. It is relevant
when the UI and API use different origins. It is not authentication and does
not prevent non-browser clients from making requests.

## Frontend and integration

### 20. What happens after a user submits a web form?

The browser validates required fields, JavaScript handles the submit event,
and the client sends an HTTP request with a method, URL, headers, and body.
The server validates and processes it, then returns a status and usually JSON.
The frontend checks the response and updates the UI or displays an error.

### 21. What is the difference between `textContent` and `innerHTML`?

`textContent` inserts data as text. `innerHTML` parses a string as markup and
can create cross-site scripting vulnerabilities if that string contains
untrusted input. Prefer `textContent` or safe DOM APIs for user-provided data.

### 22. How should a frontend handle API errors?

Check the HTTP status before treating a response as success. Parse a
documented error shape when possible, show a useful message, preserve user
input where appropriate, and avoid silently converting failures into
success-shaped results.

## Testing and deployment

### 23. What kinds of tests would you write for a full-stack CRUD API?

Unit tests cover validation and isolated logic. API tests cover routes,
status codes, and response schemas. Database integration tests use an
isolated test database and clean up records. Browser tests cover important
user flows and error states. Tests should not mutate a developer's real data.

### 24. How do environment variables help manage configuration?

They separate environment-specific values (database host, port, user, and
secret) from source code. Each environment supplies its own values at
startup. Do not commit credentials; use a secret manager or protected
deployment configuration in production.

### 25. What should change before deploying a learning CRUD app to production?

Add authentication and authorization, HTTPS, secure secret management,
database migrations, a connection pool, structured logs, monitoring,
automated tests, input and rate limits appropriate to the app, backups, and
deployment configuration. Review password hashing and error handling, and do
not expose sensitive details in API responses.
