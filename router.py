from fastapi import FastAPI, Response
import models
import authentication
import bookings

app = FastAPI()

@app.get("/")
async def read_root():
    return {"message": "If there was an endpoint."}

@app.post("/register")
async def register_user(user: models.User, response: Response):
    hashed_password = authentication.hash_password(user.password)
    user.password = hashed_password
    users_db = authentication.get_user_db()
    if user.username in users_db:
        response.status_code = 400
        return {"message": "Username already exists."}
    users_db[user.username] = user.model_dump()
    authentication.save_user_db(users_db)
    return {"message": "User registered successfully."}

#login, and session bs
@app.post("/login")
async def login_user(user: models.User, response: Response):
    users_db = authentication.get_user_db()
    if user.username not in users_db:
        response.status_code = 401
        return {"message": "Invalid username or password."}
    
    stored_user = models.User.model_validate(users_db[user.username])
    if not authentication.check_password(user.password, stored_user.password):
        response.status_code = 401
        return {"message": "Invalid username or password."}
    
    session_token = authentication.create_session(user.username)
    return {"message": "Login successful.", "session_token": session_token}

@app.get("/bookings")
async def get_bookings(session_token: str, response: Response):
    if session_token not in authentication._sessions:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
    bookings_db = bookings.get_bookings_db()
    user_bookings = [booking for booking in bookings_db.values() if booking["user"]["username"] == authentication._sessions[session_token]]
    return {"bookings": user_bookings}

@app.get("/booking/{booking_id}")
async def get_booking(booking_id: int, session_token: str, response: Response):
    if session_token not in authentication._sessions:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
    bookings_db = bookings.get_bookings_db()
    booking_id_str = str(booking_id)
    
    if booking_id_str not in bookings_db:
        response.status_code = 404
        return {"message": "Booking ID does not exist."}
    
    booking = bookings_db[booking_id_str]
    username = authentication._sessions[session_token]
    
    if booking["user"]["username"] != username and username not in authentication.get_admin_list():
        response.status_code = 403
        return {"message": "Access denied. You can only view your own bookings."}
    
    return {"booking": booking}

@app.get("/allbookings") #for admin users only
async def get_all_bookings(session_token: str, response: Response):
    if session_token not in authentication._sessions:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
    username = authentication._sessions[session_token]
    admin_list = authentication.get_admin_list()
    if username not in admin_list:
        response.status_code = 403
        return {"message": "Access denied. Admins only."}
    
    bookings_db = bookings.get_bookings_db()
    return {"bookings": list(bookings_db.values())}

@app.post("/bookings")
async def create_booking(booking: models.Booking, session_token: str, response: Response):
    if session_token not in authentication._sessions:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
    username = authentication._sessions[session_token]
    return bookings.add_booking(booking)

@app.post("/editbooking/{booking_id}")
async def edit_booking(booking_id: int, updated_booking: models.Booking, session_token: str, response: Response):
    if session_token not in authentication._sessions:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
    bookings_db = bookings.get_bookings_db()
    booking_id_str = str(booking_id)
    
    if booking_id_str not in bookings_db:
        response.status_code = 404
        return {"message": "Booking ID does not exist."}
    
    existing_booking = bookings_db[booking_id_str]
    username = authentication._sessions[session_token]
    
    if existing_booking["user"]["username"] != username and username not in authentication.get_admin_list():
        response.status_code = 403
        return {"message": "Access denied. You can only edit your own bookings."}
    
    updated_booking.bookingid = booking_id
    bookings_db[booking_id_str] = updated_booking.model_dump()
    bookings.save_bookings_db(bookings_db)
    
    return {"message": "Booking updated successfully.", "booking": updated_booking}

@app.post("/logout")
async def logout_user(session_token: str, response: Response):
    if session_token in authentication._sessions:
        del authentication._sessions[session_token]
        return {"message": "Logout successful."}
    else:
        response.status_code = 401
        return {"message": "Invalid session token."}
    
@app.get("/tmoperao",status_code=418)
async def tmoperao():
    return {"It is": "T. M. Opera O", "Let's hear it now!": "T. M. Opera O"}