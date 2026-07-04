from json import JSONEncoder, JSONDecoder
from bcrypt import hashpw, gensalt  # too long to fix. dont use
import uuid
import hashlib

# how the hell do i make a user db within 10 min? a single json file it is then!

def get_user_db():
    try:
        with open("users.json", "r") as f:
            return JSONDecoder().decode(f.read())
    except FileNotFoundError:
        return {}
    
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def check_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def save_user_db(users_db):
    with open("users.json", "w") as f:
        f.write(JSONEncoder().encode(users_db))

def init_user_db():
    global _users_db
    _users_db = get_user_db()

_users_db = {}
_sessions = {} #do not persistently store sessions, they are temporary and should be cleared on server restart
_users_admin_list = ["admin","tazunahayakawa",]

def get_admin_list(): #in case we want to add more admins later
    try:
        with open("admin_list.json", "r") as f:
            return JSONDecoder().decode(f.read())
    except FileNotFoundError:
        return _users_admin_list

def save_admin_list(admin_list): #persistence storage!
    with open("admin_list.json", "w") as f:
        f.write(JSONEncoder().encode(admin_list))

def add_admin(username: str):
    admin_list = get_admin_list()
    if username not in admin_list:
        admin_list.append(username)
        save_admin_list(admin_list)

#make sure the user is authenticated first before creating a session
def create_session(username: str) -> str:
    session_token = str(uuid.uuid4())
    _sessions[session_token] = username
    return session_token