"""Forgot the admin password?  Run:  python reset_password.py
Documents and history are kept. You will be asked for a new password next time."""
import database

database.init_db()
database.delete_setting("admin_password")
print("Administrator password removed. Open the app and create a new one.")
