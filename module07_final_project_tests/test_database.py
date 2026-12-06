import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_find_booking_returns_a_dictionary(tmp_path):
    db_file = make_db(tmp_path)
    booking = database.find_booking(db_file, "K600")
    assert booking["member"] == "Sam Ortiz"
    assert booking["class_id"] == "C20"


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_bookings(db_file)) == 6
    assert len(database.query_all(db_file, "SELECT * FROM classes")) == 7
    assert database.waiting_requests(db_file) == []


def test_find_booking_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K60") is None
    assert database.find_booking(db_file, "K600 ") is None
    assert database.find_class(db_file, "C2") is None


def test_sql_in_a_booking_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K600' OR '1'='1") is None
    assert len(database.all_bookings(db_file)) == 6


def test_classes_on_day_lists_only_that_day(tmp_path):
    db_file = make_db(tmp_path)
    ids = [c["class_id"] for c in database.classes_on_day(db_file, "Tuesday")]
    assert ids == ["C22", "C23"]
    assert database.classes_on_day(db_file, "Sunday") == []


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    assert database.add_change_request(db_file, "K601", "C24") == 1
    assert database.add_change_request(db_file, "K600", "C25") == 2
    waiting = database.waiting_requests(db_file)
    assert [r["number"] for r in waiting] == [1, 2]
    assert waiting[0]["status"] == "waiting"
    assert database.find_booking(db_file, "K601")["class_id"] == "C22"


def test_approve_changes_the_class_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K601", "C24")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_booking(db_file, "K601")["class_id"] == "C24"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K601", "C24")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_booking(db_file, "K601")["class_id"] == "C22"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.find_booking(db_file, "K601")["class_id"] == "C22"


def test_unknown_request_number(tmp_path):
    db_file = make_db(tmp_path)
    assert database.approve_request(db_file, 99) == "There is no request 99."
    assert database.reject_request(db_file, 99) == "There is no request 99."


def test_bookings_by_status_counts_bookings(tmp_path):
    db_file = make_db(tmp_path)
    report = database.bookings_by_status(db_file)
    assert report == [
        {"status": "booked", "bookings": 5},
        {"status": "cancelled", "bookings": 1},
    ]


def test_set_spots_left(tmp_path):
    db_file = make_db(tmp_path)
    database.set_spots_left(db_file, "C23", 4)
    assert database.find_class(db_file, "C23")["spots_left"] == 4


def test_set_spots_left_leaves_other_classes_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_spots_left(db_file, "C23", 4)
    assert database.find_class(db_file, "C22")["spots_left"] == 2
    assert database.find_class(db_file, "C24")["spots_left"] == 4
