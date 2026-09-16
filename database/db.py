import sys
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import os
import time
import subprocess
import mysql.connector
from mysql.connector import Error


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "newssense_ai",
    "port": 3306,
    "charset": "utf8"
}

MYSQL_STARTED = False


# =========================================================
# AUTO-START MySQL (WAMP)
# =========================================================

def start_mysql():
    """Try to start MySQL if it is not running."""

    global MYSQL_STARTED

    if MYSQL_STARTED:
        return

    mysqld_path = r"C:\wamp\bin\mysql\mysql5.0.51b\bin\mysqld-nt.exe"

    if not os.path.exists(mysqld_path):
        print("MySQL not found at:", mysqld_path)
        return

    try:
        subprocess.Popen(
            [mysqld_path, "--console"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        print("Starting MySQL...")
        time.sleep(3)
        MYSQL_STARTED = True

    except Exception as e:
        print("Could not start MySQL:", e)


# =========================================================
# CREATE DATABASE CONNECTION
# =========================================================

def get_connection():
    """
    Create and return a MySQL connection.

    Auto-starts MySQL if it is not running.
    """

    try:
        connection = mysql.connector.connect(**DB_CONFIG)

        if connection.is_connected():
            return connection

    except Error:

        # MySQL might be stopped - try to start it
        start_mysql()

        try:
            connection = mysql.connector.connect(**DB_CONFIG)

            if connection.is_connected():
                return connection

        except Error as e:
            print("MySQL Connection Error:", e)

    return None


# =========================================================
# TEST DATABASE CONNECTION
# =========================================================

def test_connection():

    connection = get_connection()

    if connection:

        print("===================================")
        print(" MySQL Connection Successful")
        print(" Database: newssense_ai")
        print("===================================")

        connection.close()

        return True

    print("===================================")
    print(" MySQL Connection Failed")
    print("===================================")

    return False


# =========================================================
# RUN TEST
# =========================================================

if __name__ == "__main__":
    test_connection()