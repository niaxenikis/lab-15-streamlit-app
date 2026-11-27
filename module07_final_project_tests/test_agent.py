import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import SomaTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("SOMA", "Be friendly.", SomaTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K601"}),
            {"text": "You're booked for Reformer Sculpt on Tuesday."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Is my booking K601 still on?")
    assert (
        bot.history[1]["content"]
        == "Booking K601 is booked for Reformer Sculpt on Tuesday at 9:00 am."
    )


def test_made_up_booking_id_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_class_switch", {"booking_id": "K601", "new_class_id": "C25"}
            ),
            {"text": "What is your booking ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move me to Thursday's 7 am reformer class")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_class_switch_over_three_messages_files_one_request(tmp_path):
    model = FakeModel(
        [
            {"text": "Sure, what is your booking ID?"},
            {"text": "Which class would you like?"},
            ask_for_tool(
                "request_class_switch", {"booking_id": "K601", "new_class_id": "C24"}
            ),
            {"text": "I sent your switch to staff."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("I want to switch my class")
    bot.respond("It's booking K601")
    bot.respond("Class C24")
    waiting = database.waiting_requests(bot.tools.db_file)
    assert len(waiting) == 1
    assert waiting[0]["booking_id"] == "K601"
    assert waiting[0]["new_class_id"] == "C24"


def test_keyword_model_takes_over_when_ollama_is_off(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("What reformer classes are on Tuesday?")
    assert "C22 Reformer Sculpt" in reply
