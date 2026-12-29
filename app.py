import hashlib
import logging
import os
import secrets
from pathlib import Path

import mysql.connector
from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent
STATIC_DIR = ROOT_DIR / "static"
DATABASE_NAME = os.getenv("MYSQL_DATABASE", "crud python")
PASSWORD_HASH_ITERATIONS = 600_000

app = FastAPI(title="Users CRUD API")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class UserInput(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailid: EmailStr
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserView(BaseModel):
    firstname: str
    lastname: str
    emailid: EmailStr


def connect_to_database():
    """Open a MySQL connection using the MYSQL_* environment variables."""
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=DATABASE_NAME,
    )


def hash_password(password: str) -> str:
    """Store a salted PBKDF2 hash instead of the original password."""
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    return "pbkdf2_sha256${}${}${}".format(
        PASSWORD_HASH_ITERATIONS, salt.hex(), password_hash.hex()
    )


def run_query(query: str, values: tuple = (), fetch: bool = False):
    """Run one parameterized SQL query and close its connection afterwards."""
    connection = None
    cursor = None
    try:
        connection = connect_to_database()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, values)
        rows = cursor.fetchall() if fetch else None
        connection.commit()
        return rows, cursor.rowcount
    except mysql.connector.IntegrityError:
        raise
    except mysql.connector.Error as error:
        logger.exception("MySQL query failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database operation failed. Check the MySQL service and schema.",
        ) from error
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users", response_model=list[UserView])
def list_users():
    rows, _ = run_query(
        "SELECT firstname, lastname, emailid FROM users ORDER BY lastname, firstname",
        fetch=True,
    )
    return rows


@app.post("/api/users", response_model=UserView, status_code=status.HTTP_201_CREATED)
def create_user(user: UserInput):
    try:
        run_query(
            "INSERT INTO users (firstname, lastname, emailid, password) "
            "VALUES (%s, %s, %s, %s)",
            (
                user.firstname.strip(),
                user.lastname.strip(),
                str(user.emailid).lower(),
                hash_password(user.password),
            ),
        )
    except mysql.connector.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    return UserView(
        firstname=user.firstname.strip(),
        lastname=user.lastname.strip(),
        emailid=str(user.emailid).lower(),
    )


@app.get("/api/users/{emailid}", response_model=UserView)
def get_user(emailid: EmailStr):
    rows, _ = run_query(
        "SELECT firstname, lastname, emailid FROM users WHERE emailid = %s",
        (str(emailid).lower(),),
        fetch=True,
    )
    if not rows:
        raise HTTPException(status_code=404, detail="User not found.")
    return rows[0]


@app.put("/api/users/{emailid}", response_model=UserView)
def update_user(emailid: EmailStr, user: UserUpdate):
    values = [
        user.firstname.strip(),
        user.lastname.strip(),
        str(user.emailid).lower(),
    ]
    query = "UPDATE users SET firstname = %s, lastname = %s, emailid = %s"
    if user.password:
        query += ", password = %s"
        values.append(hash_password(user.password))
    query += " WHERE emailid = %s"
    values.append(str(emailid).lower())

    try:
        _, changed = run_query(query, tuple(values))
    except mysql.connector.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    if changed == 0:
        rows, _ = run_query(
            "SELECT emailid FROM users WHERE emailid = %s",
            (str(emailid).lower(),),
            fetch=True,
        )
        if not rows:
            raise HTTPException(status_code=404, detail="User not found.")
    return UserView(
        firstname=user.firstname.strip(),
        lastname=user.lastname.strip(),
        emailid=str(user.emailid).lower(),
    )


@app.delete("/api/users/{emailid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(emailid: EmailStr):
    _, deleted = run_query(
        "DELETE FROM users WHERE emailid = %s", (str(emailid).lower(),)
    )
    if deleted == 0:
        raise HTTPException(status_code=404, detail="User not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
