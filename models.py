from dataclasses import dataclass
from pydantic import BaseModel
from typing import Optional
from datetime import date, time

class User(BaseModel):
    username: str
    password: str # PLEASE HASH THIS FIRST

class Booking(BaseModel):
    bookingid: Optional[int] = None
    username: str
    bookingdate: date
    starttime: time
    endtime: time
    room: str
