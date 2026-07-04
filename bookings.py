from json import JSONEncoder, JSONDecoder
import models

_bookings_db = {}

def get_bookings_db():
    try:
        with open("bookings.json", "r") as f:
            return JSONDecoder().decode(f.read())
    except FileNotFoundError:
        return {}
    
def save_bookings_db(bookings_db):
    with open("bookings.json", "w") as f:
        f.write(JSONEncoder().encode(bookings_db))

def init_bookings_db():
    global _bookings_db
    _bookings_db = get_bookings_db()

def add_booking(booking: models.Booking):
    global _bookings_db
    booking_id = str(len(_bookings_db) + 1)
    booking.bookingid = int(booking_id)
    _bookings_db[booking_id] = booking.model_dump()
    save_bookings_db(_bookings_db)
    return booking