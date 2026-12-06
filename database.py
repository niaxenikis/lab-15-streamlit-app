# database.py
# Author: Antonia Xenikis

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


# --- Lookups by key ---------------------------------------------------------


def find_class(db_file, class_id):
    """Return one class, or None if there is no class with exactly this ID."""
    return query_one(db_file, "SELECT * FROM classes WHERE class_id = ?", (class_id,))


def find_booking(db_file, booking_id):
    """Return one booking, or None if there is no booking with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
    )


def classes_on_day(db_file, day):
    """Return every class on one day, like Monday, in class ID order."""
    return query_all(
        db_file, "SELECT * FROM classes WHERE day = ? ORDER BY class_id", (day,)
    )


# --- Change requests --------------------------------------------------------


def add_change_request(db_file, booking_id, new_class_id):
    """File a class switch for staff and return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (booking_id, new_class_id) VALUES (?, ?)",
        (booking_id, new_class_id),
    )


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return every request still waiting for staff, oldest first."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Move the booking to the new class, then mark the request approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
        (request["new_class_id"], request["booking_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark the request rejected. The booking does not change."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


# --- Lists for main.py ------------------------------------------------------


def all_bookings(db_file):
    """Return every booking, in booking ID order."""
    return query_all(db_file, "SELECT * FROM bookings ORDER BY booking_id")


def all_classes(db_file):
    """Return every class, in class ID order."""
    return query_all(db_file, "SELECT * FROM classes ORDER BY class_id")


# --- Staff tab: report and edit ----------------------------------------------------------------


def bookings_by_status(db_file):
    """Return how many bookings have each status."""
    sql = (
        "SELECT status, COUNT(*) AS bookings FROM bookings "
        "GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_spots_left(db_file, class_id, spots_left):
    """Set how many spots are left in one class."""
    change(
        db_file,
        "UPDATE classes SET spots_left = ? WHERE class_id = ?",
        (spots_left, class_id),
    )


def class_ids(db_file):
    """Return every class ID, for the edit form's dropdown."""
    rows = query_all(db_file, "SELECT class_id FROM classes ORDER BY class_id")
    return [row["class_id"] for row in rows]
