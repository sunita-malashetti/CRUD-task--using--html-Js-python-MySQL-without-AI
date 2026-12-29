# Users CRUD — FastAPI, HTML, JavaScript, and MySQL

A small REST API and single-page user manager. Add, list, edit, and delete users
without leaving the page. The interface and API are served by the same FastAPI
application, so there is no separate front-end server or cross-origin setup.

## Requirements

- Python 3.10 or later
- MySQL Server 8 or later
- A terminal in the project folder

## 1. Create and activate a virtual environment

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

## 2. Install Python packages

```bash
python -m pip install -r requirements.txt
```

## 3. Create the MySQL database and table

Run the included schema in the MySQL command-line client.

Windows PowerShell:

```powershell
Get-Content .\schema.sql | mysql -u root -p
```

macOS, Linux, or Windows Command Prompt:

```bash
mysql -u root -p < schema.sql
```

Enter your MySQL password when prompted. The script creates the database named
`crud python` and the `users` table if they do not already exist. The database
name contains a space and is quoted with backticks in `schema.sql`.

The table has the requested columns: `firstname`, `lastname`, `emailid`, and
`password`. `emailid` is the primary key so each user can be found and updated
without adding an extra column. The `password` column stores a salted PBKDF2
hash, not the original password. This demo has no login/authentication feature,
and password values are never sent back to the browser.

## 4. Set database connection options

Defaults are `localhost`, port `3306`, user `root`, an empty password, and
database `crud python`. Set environment variables before starting the server
when your MySQL settings differ.

Windows PowerShell:

```powershell
$env:MYSQL_HOST = "localhost"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "your-mysql-password"
# Optional; defaults to "crud python"
$env:MYSQL_DATABASE = "crud python"
```

macOS or Linux:

```bash
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD='your-mysql-password'
# Optional; defaults to "crud python"
export MYSQL_DATABASE='crud python'
```

Use the same terminal session to start the application so it inherits these
settings. Do not commit real database credentials to source control.

## 5. Start and open the application

From the project directory (with the virtual environment activated):

```bash
python -m uvicorn app:app --reload
```

On Windows, after setup is complete, you can instead double-click `run.bat`.
It starts the API and opens the application in your browser. Leave the
“Users CRUD API” window open while using the app.

Open <http://127.0.0.1:8000/>. The single page includes the create/edit form,
users table, navigation links, and delete actions. The API documentation is at
<http://127.0.0.1:8000/docs>.

The interface is served from `/`, its CSS and JavaScript from `/static/`, and
the REST endpoints from `/api/users`. Use these application URLs rather than
opening `index.html` directly: a `file://` page cannot call the API. If opened
directly, the page displays this instruction, lets you fill in the fields but
cannot save them, and removes any query string from its address.

## REST endpoints

| Method | URL | Action |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{emailid}` | Get one user |
| `POST` | `/api/users` | Create a user |
| `PUT` | `/api/users/{emailid}` | Update a user; omit `password` to keep it |
| `DELETE` | `/api/users/{emailid}` | Delete a user |

Example create request:

```json
{
  "firstname": "Ada",
  "lastname": "Lovelace",
  "emailid": "ada@example.com",
  "password": "choose-a-password"
}
```

Names and email are required. Passwords must be at least eight characters.
Successful create returns `201`; duplicate email returns `409`; a missing user
returns `404`. Database connection or query errors are logged by the server and
reported as `503` responses.

## Troubleshooting

- **Cannot connect to MySQL:** Confirm MySQL is running, then check `MYSQL_HOST`,
  `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_PASSWORD`.
- **Unknown database or table:** Run `schema.sql` and confirm `MYSQL_DATABASE`
  is set to `crud python` (or to the database name you created).
- **phpMyAdmin shows an empty users table:** Select the `crud python` database
  and then its `users` table. `crud-task-python` is a different database and
  is not the one this app uses by default.
- **Page does not load:** Start Uvicorn from the project directory and open
  `http://127.0.0.1:8000/`. Keep the terminal running while you use the page.
- **Port 8000 is in use:** Start on another port, for example
  `python -m uvicorn app:app --reload --port 8001`, then open
  `http://127.0.0.1:8001/`.
