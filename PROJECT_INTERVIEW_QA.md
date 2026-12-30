# Users CRUD Project — Interview Questions and Answers

Use these answers as a guide and adapt them to your own explanation. This
project uses FastAPI, Python, HTML, CSS, JavaScript, and MySQL.

## 1. Can you describe this project?

It is a small full-stack user directory. The browser displays a form and a
table. JavaScript calls a FastAPI REST API to create, list, update, and delete
users, while the API stores the data in MySQL. FastAPI serves both the static
page and API, so the browser uses one origin.

## 2. What happens when the user creates a record?

The form handler prevents a normal page submission, reads the fields, builds a
JSON object, and sends a `POST /api/users` request. FastAPI validates the JSON
with the `UserInput` Pydantic model. The route hashes the password, inserts the
values with a parameterized query, and returns the created user without the
password. The browser then reloads the list.

## 3. Why use FastAPI?

FastAPI provides route declarations, request parsing, Pydantic validation,
response-model serialization, HTTP error handling, and generated OpenAPI docs.
This keeps the API concise and makes it easy to inspect requests at `/docs`.

## 4. What do the Pydantic models do?

`UserInput` describes fields accepted during creation. `UserUpdate` allows the
password to be omitted while requiring the other fields. `UserView` describes
the safe response shape. FastAPI validates input against these models and
serializes output accordingly.

## 5. How is user data stored?

The `users` table stores an auto-incrementing `id`, first name, last name,
email, and password hash. `emailid` is unique and is used by this API as the
user-facing identifier. Queries select explicit columns, so password hashes
are not included in list or detail responses.

## 6. How are SQL injection risks reduced?

The API passes values separately from the SQL statement using MySQL Connector
placeholders:

```python
cursor.execute(
    "SELECT firstname, lastname FROM users WHERE emailid = %s",
    (emailid,),
)
```

It does not concatenate user input into SQL text. Parameterization protects
values; table and column names should remain fixed or be allow-listed.

## 7. How are passwords protected?

The app generates a random salt for each password and derives a PBKDF2-HMAC
SHA-256 hash using 600,000 iterations. It stores the algorithm, iteration
count, salt, and derived hash, not the original password. The project does not
implement login or password verification, so production authentication would
need a vetted password-hashing library and a complete account flow.

## 8. Why is a salt used?

A unique random salt makes identical passwords produce different stored
hashes. It also prevents attackers from reusing precomputed hash tables
against many accounts. A salt is not a secret; the password hash remains
one-way.

## 9. How does the app handle duplicate emails and missing users?

The supplied schema defines a unique constraint on `emailid`. If an insert or
update violates that constraint, the API returns `409 Conflict`. Existing
tables need the same constraint for duplicate detection to be reliable.
Detail, update, and delete operations return `404 Not Found` when the requested
email does not exist.

## 10. How does database access work?

`run_query` opens a MySQL connection, creates a dictionary cursor, executes
one parameterized query, commits, and closes the cursor and connection in a
`finally` block. MySQL errors are logged and returned as `503 Service
Unavailable`. A larger deployment could use a connection pool.

## 11. How does editing preserve the password?

When edit mode starts, the form clears the password field and makes it
optional. The frontend omits an empty password from the request. The update
route then leaves the password column unchanged. If a new password is
provided, it is validated and hashed before the update.

## 12. How does the frontend avoid inserting user text as HTML?

The renderer creates table cells and assigns values through `textContent`.
This treats names and email addresses as text instead of interpreting them as
HTML markup, reducing the risk of DOM-based cross-site scripting.

## 13. How are API errors displayed?

`requestJson` checks `response.ok`. If the server returns an error, it tries
to read FastAPI's `detail` field and throws an `Error`. The form and list
handlers catch that error and display its message in the page's live status
region.

## 14. Why does opening `index.html` directly not work?

The page uses relative browser requests to `/api/users`. A `file://` document
has no FastAPI origin to receive those requests. The supported flow is to
start Uvicorn (or `run.bat` on Windows) and open `http://127.0.0.1:8000/`.

## 15. What are the main limitations?

It is a local learning app. It has no authentication or authorization, no
automated test suite, no database migrations, no connection pool, and no
production deployment configuration. Production use would require addressing
those concerns, adding HTTPS, managing secrets securely, and reviewing access
control and operational logging.

## 16. How would you test it?

I would test request validation and each HTTP status, then use an isolated
test database to exercise create, list, get, update, duplicate-email, and
delete flows. Frontend tests could verify form submission, loading/error
states, and rendering. Integration tests should clean up their records and
never rely on a developer's personal database.
