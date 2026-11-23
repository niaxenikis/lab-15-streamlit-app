-- schema.sql for SOMA by Nia
-- Safe to run more than once: CREATE TABLE IF NOT EXISTS and INSERT OR IGNORE
-- never add duplicates or print errors on a second run.

CREATE TABLE IF NOT EXISTS classes (
    class_id    TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    style       TEXT NOT NULL,      -- reformer or heated mat
    day         TEXT NOT NULL,
    time        TEXT NOT NULL,
    instructor  TEXT NOT NULL,
    spots_left  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id  TEXT PRIMARY KEY,
    member      TEXT NOT NULL,
    class_id    TEXT NOT NULL,
    status      TEXT NOT NULL       -- booked or cancelled
);

-- Starts empty: requests appear when the agent files them.
CREATE TABLE IF NOT EXISTS change_requests (
    number        INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id    TEXT NOT NULL,
    new_class_id  TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO classes VALUES ('C20', 'Reformer Foundations', 'reformer',   'Monday',    '6:00 pm', 'Maya', 3);
INSERT OR IGNORE INTO classes VALUES ('C21', 'Heated Mat Flow',      'heated mat', 'Monday',    '7:00 am', 'Nia',  8);
INSERT OR IGNORE INTO classes VALUES ('C22', 'Reformer Sculpt',      'reformer',   'Tuesday',   '9:00 am', 'Nia',  2);
INSERT OR IGNORE INTO classes VALUES ('C23', 'Heated Mat Core',      'heated mat', 'Tuesday',   '6:00 pm', 'Maya', 0);
INSERT OR IGNORE INTO classes VALUES ('C24', 'Reformer Strength',    'reformer',   'Wednesday', '5:30 pm', 'Jess', 4);
INSERT OR IGNORE INTO classes VALUES ('C25', 'Reformer Foundations', 'reformer',   'Thursday',  '7:00 am', 'Maya', 1);
INSERT OR IGNORE INTO classes VALUES ('C26', 'Heated Mat Stretch',   'heated mat', 'Saturday',  '9:00 am', 'Jess', 10);

INSERT OR IGNORE INTO bookings VALUES ('K600', 'Sam Ortiz',   'C20', 'booked');
INSERT OR IGNORE INTO bookings VALUES ('K601', 'Ava Kim',     'C22', 'booked');
INSERT OR IGNORE INTO bookings VALUES ('K602', 'Lena Ford',   'C23', 'booked');
INSERT OR IGNORE INTO bookings VALUES ('K603', 'Omar Haddad', 'C25', 'booked');
INSERT OR IGNORE INTO bookings VALUES ('K604', 'Priya Nair',  'C21', 'cancelled');
INSERT OR IGNORE INTO bookings VALUES ('K605', 'Jordan Lee',  'C26', 'booked');