import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from jose import JWTError, jwt
import uuid

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

def create_access_token(user_id: str, email: str):

    jti = str(uuid.uuid4())#f"{user_id}-{datetime.utcnow().timestamp()}"
    expires = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    issued = datetime.utcnow()

    payload = {
        "sub": user_id,
        "mail": email,
        "jid": jti,  
        "exp": expires

    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token, jti, issued, expires

def decode_access_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None