# Users CRUD — FastAPI, HTML, JavaScript, and MySQL

A small full-stack user directory. The browser UI lets you create, view, edit,
and delete users through a FastAPI REST API backed by MySQL. FastAPI serves the
page, JavaScript, and API from one origin, so a separate front-end server is
not needed.

## Features

- Create, list, edit, and delete users
- Validate request data with Pydantic and `EmailStr`
- Store passwords as salted PBKDF2-HMAC-SHA256 hashes
- Use parameterized MySQL queries
- Display API and database errors in the page
- Serve the UI and API together at `http://127.0.0.1:8000/`

> This is a learning project, not a production authentication system. It has
> no login, user authorization, password verification, or account recovery.

## Project layout

```text
.
├── app.py                              # FastAPI routes and MySQL operations
├── schema.sql                          # Database and users table
├── requirements.txt                    # Python dependencies
├── run.bat                              # Windows launcher
├── static/
│   ├── index.html                       # Page and form
│   ├── app.js                           # Fetch requests and UI behavior
│   └── styles.css                       # Page styles
├── PROJECT_INTERVIEW_QA.md              # Questions about this project
└── PYTHON_FULLSTACK_INTERVIEW_QA.md     # Broader Python full-stack Q&A
```

## Requirements

- Python 3.10 or later
- MySQL Server 8 or later
- A terminal in the project directory

## Installation

### 1. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
py -m venv .venv
.venv\Scripts\activate
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

`source` is a macOS/Linux shell command; use the PowerShell or Command Prompt
commands above on Windows.

### 2. Install dependencies

With the virtual environment active:

```console
python -m pip install -r requirements.txt
```

The dependencies are FastAPI, Uvicorn, MySQL Connector/Python, and
`email-validator` (used by Pydantic's `EmailStr` type).

### 3. Create the database and table

Make sure MySQL is running, then execute `schema.sql`.

Windows PowerShell:

```powershell
Get-Content .\schema.sql | mysql -u root -p
```

Windows Command Prompt, macOS, or Linux:

```console
mysql -u root -p < schema.sql
```

Enter the MySQL password when prompted. The script creates the `crud-task-python`
database and a `users` table if they do not already exist. In phpMyAdmin, select
the `crud-task-python` database and use **Import** to run `schema.sql`.

The table has an auto-increment `id`, first and last names, a unique `emailid`,
and a `password` column. The app orders the directory by descending `id`.
The password column holds a salted hash, not the original password.

> `CREATE TABLE IF NOT EXISTS` does not alter a table that already exists. If
> you have a pre-existing table, check that it has `id`, `firstname`,
> `lastname`, `emailid`, and `password` columns, and that email addresses are
> unique. Back up existing data before changing a table.

### 4. Configure the MySQL connection

Defaults are host `localhost`, port `3306`, user `root`, an empty password, and
database `crud-task-python`. If these differ, set environment variables before
starting the server.

PowerShell:

```powershell
$env:MYSQL_HOST = "localhost"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "your-mysql-password"
$env:MYSQL_DATABASE = "crud-task-python"
```

macOS/Linux:

```bash
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD='your-mysql-password'
export MYSQL_DATABASE='crud-task-python'
```

Keep credentials out of source control. Set these values in the same terminal
session that starts Uvicorn so the server inherits them.

## Run the application

From the project directory, with the virtual environment active:

```console
python -m uvicorn app:app --reload
```

On Windows, after creating `.venv` and installing dependencies, you can instead
double-click [`run.bat`](./run.bat). It starts the API and opens a browser. Keep
the **Users CRUD API** window open while you use the page.

Open:

- App: <http://127.0.0.1:8000/>
- Interactive API docs: <http://127.0.0.1:8000/docs>

Do not open `static/index.html` directly. A `file://` page cannot call the API;
the page disables its form and displays instructions in that case.

### Check that it is running

In another terminal:

```console
curl http://127.0.0.1:8000/api/users
```

An empty database returns `[]`. In PowerShell, the equivalent is:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users"
```

## How the application works

1. The browser requests `/`. FastAPI returns `static/index.html`.
2. The page loads `/static/styles.css` and `/static/app.js`.
3. JavaScript sends JSON requests to `/api/users`.
4. FastAPI validates JSON using Pydantic models.
5. The route runs parameterized SQL against MySQL and returns a JSON response.
6. JavaScript updates the table using DOM nodes and text content.

### Backend example

`UserInput` validates a create request before the route inserts it:

```python
class UserInput(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: EmailStr
    password: str = Field(min_length=8, max_length=128)
```

The create route stores a password hash and uses SQL placeholders for values:

```python
cursor.execute(
    "INSERT INTO users (firstname, lastname, emailid, password) "
    "VALUES (%s, %s, %s, %s)",
    (firstname, lastname, emailid, hash_password(password)),
)
```

Do not build SQL by concatenating user-provided values. Parameterized queries
keep values separate from SQL syntax.

### Frontend example

The form handler sends JSON to the create endpoint:

```javascript
await requestJson("/api/users", {
    method: "POST",
    body: JSON.stringify(user),
});
```

`requestJson` checks the HTTP status, reads FastAPI's error detail when
available, and returns JSON. The page renders user-provided values with
`textContent` rather than inserting them as HTML.

## API reference

| Method | URL | Purpose | Success |
| --- | --- | --- | --- |
| `GET` | `/api/users` | List users | `200` |
| `GET` | `/api/users/{emailid}` | Get one user | `200` |
| `POST` | `/api/users` | Create a user | `201` |
| `PUT` | `/api/users/{emailid}` | Update a user | `200` |
| `DELETE` | `/api/users/{emailid}` | Delete a user | `204` |

Email addresses are used as resource identifiers. URL-encode them when making
requests from a client that does not encode path segments automatically.

### Create a user

PowerShell:

```powershell
$body = @{
    firstname = "Ada"
    lastname = "Lovelace"
    emailid = "ada@example.com"
    password = "choose-a-password"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

Equivalent JSON body:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailid": "ada@example.com",
  "password": "choose-a-password"
}
```

### List and get users

```powershell
# List
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users"

# Get one (encode @ as %40 in the URL)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users/ada%40example.com"
```

### Update a user

First name, last name, and email are required. Leave out `password` to keep the
existing password hash:

```powershell
$body = @{
    firstname = "Ada"
    lastname = "Byron"
    emailid = "ada@example.com"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users/ada%40example.com" `
    -Method Put `
    -ContentType "application/json" `
    -Body $body
```

### Delete a user

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users/ada%40example.com" `
    -Method Delete
```

## Validation and errors

- Names are required and limited to 100 characters.
- Email must be valid; the database schema makes it unique.
- Passwords must be between 8 and 128 characters on create.
- During an update, omit the password to keep the current hash, or provide a
  new password.
- Invalid request data returns `422`.
- A duplicate email returns `409`.
- A missing user returns `404`.
- Database connection/query errors are logged and return `503`.

## Troubleshooting

- **`source` is not recognized in PowerShell:** `source` is for macOS/Linux.
  Use `.\.venv\Scripts\Activate.ps1` in PowerShell, or
  `.venv\Scripts\activate` in Command Prompt.
- **Cannot connect to MySQL:** Confirm MySQL is running and check
  `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_PASSWORD`.
- **Unknown database or table:** Run `schema.sql`; check that
  `MYSQL_DATABASE` is `crud-task-python` and that the table has the expected
  columns.
- **phpMyAdmin shows no records:** Select `crud-task-python` → `users`, then
  refresh the table. The app and phpMyAdmin must refer to the same MySQL server
  and database.
- **Page does not load:** Start Uvicorn from the project directory and open
  `http://127.0.0.1:8000/`. Keep the server process running.
- **Port 8000 is in use:** Start on another port, for example
  `python -m uvicorn app:app --reload --port 8001`, then open
  `http://127.0.0.1:8001/`.
- **Table already exists but API says `Unknown column 'id'`:** Back up the
  database and align its table structure with `schema.sql`. `CREATE TABLE IF
  NOT EXISTS` does not migrate an existing table automatically.

## Interview preparation

- [Project interview questions and answers](./PROJECT_INTERVIEW_QA.md)
- [Common Python full-stack interview questions and answers](./PYTHON_FULLSTACK_INTERVIEW_QA.md)
