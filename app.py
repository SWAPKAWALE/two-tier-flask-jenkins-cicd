import os
import time

import mysql.connector
from flask import Flask, jsonify, render_template, request
from mysql.connector import Error

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "mysql"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "appuser"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "devops"),
}


def get_db_connection():
    """Create a connection to the MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)


def initialize_database(max_attempts=15, delay_seconds=2):
    """Wait for MySQL and create the messages table."""
    for attempt in range(1, max_attempts + 1):
        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    message VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            connection.commit()
            cursor.close()
            connection.close()

            print("Database initialization completed.")
            return

        except Error as error:
            print(
                f"Database connection attempt "
                f"{attempt}/{max_attempts} failed: {error}"
            )

            if attempt == max_attempts:
                raise RuntimeError(
                    "Unable to initialize the database."
                ) from error

            time.sleep(delay_seconds)


@app.get("/")
def index():
    """Display all stored messages."""
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, message, created_at
            FROM messages
            ORDER BY id DESC
            """
        )

        messages = cursor.fetchall()
        return render_template("index.html", messages=messages)

    except Error as error:
        app.logger.error("Unable to retrieve messages: %s", error)

        return render_template(
            "index.html",
            messages=[],
            database_error=True,
        ), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


@app.post("/messages")
def create_message():
    """Validate and store a new message."""
    message = request.form.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    if len(message) > 255:
        return jsonify(
            {"error": "Message cannot exceed 255 characters."}
        ), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO messages (message) VALUES (%s)",
            (message,),
        )

        connection.commit()
        message_id = cursor.lastrowid

        return jsonify(
            {
                "id": message_id,
                "message": message,
            }
        ), 201

    except Error as error:
        app.logger.error("Unable to save message: %s", error)
        return jsonify({"error": "Database operation failed."}), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


@app.get("/health")
def health():
    """Report application and database health."""
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT 1")
        cursor.fetchone()

        return jsonify(
            {
                "status": "healthy",
                "application": "running",
                "database": "connected",
            }
        ), 200

    except Error as error:
        app.logger.error("Health check failed: %s", error)

        return jsonify(
            {
                "status": "unhealthy",
                "application": "running",
                "database": "disconnected",
            }
        ), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    initialize_database()

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=False,
    )
