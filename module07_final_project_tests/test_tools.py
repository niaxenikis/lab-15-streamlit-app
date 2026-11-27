import database
from tools import SomaTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SomaTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_booking_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_booking",
        {"booking_id": "Is my booking K601 still on?"},
        customer("Is my booking K601 still on?"),
    )
    assert reply == "Booking K601 is booked for Reformer Sculpt on Tuesday at 9:00 am."


def test_classes_on_finds_the_day_and_style_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    question = "What reformer classes are on Tuesday?"
    reply = tools.run("classes_on", {"day": question}, customer(question))
    assert "C22 Reformer Sculpt" in reply
    assert "C23" not in reply


def test_classes_on_without_a_day_asks_for_one(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("classes_on", {"day": "soon"}, customer("Any classes soon?"))
    assert reply == "Which day? Days look like Monday."


def test_class_switch_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    history = [
        {"role": "user", "content": "I want to switch my class"},
        {"role": "assistant", "content": "What is your booking ID?"},
        {"role": "user", "content": "It's booking K601"},
        {"role": "assistant", "content": "Which class?"},
        {"role": "user", "content": "Class C24"},
    ]
    reply = tools.run(
        "request_class_switch", {"booking_id": "K601", "new_class_id": "C24"}, history
    )
    assert reply == "Request 1 was sent to staff. The class has not changed yet."
    assert database.find_booking(tools.db_file, "K601")["class_id"] == "C22"
    check = tools.run(
        "check_request", {"number": "1"}, customer("What about request 1?")
    )
    assert check == "Request 1 for booking K601 is waiting for staff."


def test_switch_without_a_booking_id_files_nothing(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_class_switch",
        {"booking_id": "K601", "new_class_id": "C25"},
        customer("Please move me to Thursday's 7 am reformer class"),
    )
    assert "has not given that booking ID" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_switch_into_a_full_class_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_class_switch",
        {"booking_id": "K600", "new_class_id": "C23"},
        customer("Move K600 to C23"),
    )
    assert reply == "Class C23 is full."
    assert database.waiting_requests(tools.db_file) == []


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("cancel_booking", {"booking_id": "K600"}, customer("Cancel K600"))
    assert reply == "There is no tool named cancel_booking."


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_booking", {}, customer("Is my booking on?"))
    assert reply == "The booking ID is missing. Ask the customer for it."


def test_made_up_booking_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_booking", {"booking_id": "K602"}, customer("Is K601 still on?")
    )
    assert "has not given that booking ID" in reply
