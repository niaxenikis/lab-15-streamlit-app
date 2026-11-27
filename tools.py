# tools.py
# Author: Antonia Xenikis

import database

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class SomaTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.classes_on,
            self.look_up_booking,
            self.request_class_switch,
            self.check_request,
        ]

    def classes_on(self, day):
        """List the classes on one day, with style, time, instructor and spots left.

        Args:
            day: The day of the week, like Tuesday.
        """
        text = day.lower()
        for name in DAYS:
            if name.lower() in text:
                classes = database.classes_on_day(self.db_file, name)
                if "reformer" in text:
                    classes = [c for c in classes if c["style"] == "reformer"]
                elif "heated" in text or "mat" in text:
                    classes = [c for c in classes if c["style"] == "heated mat"]
                if classes == []:
                    return f"There are no matching classes on {name}."
                parts = []
                for c in classes:
                    parts.append(
                        f"{c['class_id']} {c['name']} ({c['style']}) at {c['time']} "
                        f"with {c['instructor']}, {c['spots_left']} spots left"
                    )
                return f"{name}: " + "; ".join(parts) + "."
        return "Which day? Days look like Monday."

    def look_up_booking(self, booking_id):
        """Look up the class and status of one booking.

        Args:
            booking_id: The booking ID, like K600.
        """
        for word in booking_id.upper().split():
            booking = database.find_booking(self.db_file, word.strip("?.!,"))
            if booking is not None:
                c = database.find_class(self.db_file, booking["class_id"])
                return (
                    f"Booking {booking['booking_id']} is {booking['status']} for "
                    f"{c['name']} on {c['day']} at {c['time']}."
                )
        return "No booking with that ID was found. Booking IDs look like K600."

    def request_class_switch(self, booking_id, new_class_id):
        """Ask staff to move one booking to a different class. Staff must approve it.

        Args:
            booking_id: The booking ID, like K600.
            new_class_id: The class ID to switch into, like C24.
        """
        booking_id = booking_id.upper()
        new_class_id = new_class_id.upper()
        booking = database.find_booking(self.db_file, booking_id)
        if booking is None:
            return "No booking with that ID was found. Booking IDs look like K600."
        if booking["status"] != "booked":
            return f"Booking {booking_id} is {booking['status']}, so it cannot be switched."
        new_class = database.find_class(self.db_file, new_class_id)
        if new_class is None:
            return "No class with that ID was found. Class IDs look like C20."
        if booking["class_id"] == new_class_id:
            return f"Booking {booking_id} is already in class {new_class_id}."
        if new_class["spots_left"] < 1:
            return f"Class {new_class_id} is full."
        number = database.add_change_request(self.db_file, booking_id, new_class_id)
        return f"Request {number} was sent to staff. The class has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one class switch request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        booking_id = request["booking_id"]
        if request["status"] == "waiting":
            return f"Request {number} for booking {booking_id} is waiting for staff."
        return f"Request {number} for booking {booking_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "classes_on":
            day = self.clean(arguments, "day")
            if day == "":
                return "The day is missing. Ask the customer which day."
            return self.classes_on(day)
        if name == "look_up_booking":
            booking_id = self.clean(arguments, "booking_id")
            if booking_id == "":
                return "The booking ID is missing. Ask the customer for it."
            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."
            return self.look_up_booking(booking_id)
        if name == "request_class_switch":
            booking_id = self.clean(arguments, "booking_id")
            new_class_id = self.clean(arguments, "new_class_id")
            if booking_id == "" or new_class_id == "":
                return "The booking ID and the new class ID are both needed."
            if not self.customer_said(history, booking_id):
                return "The customer has not given that booking ID. Ask them for it."
            if not self.customer_said(history, new_class_id):
                return "The customer has not given that class ID. Ask them for it."
            return self.request_class_switch(booking_id, new_class_id)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
