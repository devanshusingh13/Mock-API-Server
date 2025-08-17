from datetime import datetime
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.utils.jwt_handler import SECRET_KEY, ALGORITHM
from app.database.db_model_v2 import User, Session
from app.database.db import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

#oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/mockserver/login")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/mockserver/login")


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    print("get_current_user")
    print("Token recieved:", token)
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        print("Decoded jwt token:", payload)

        user_id = payload.get("sub")
        jid = payload.get("jid")

        if not user_id or not jid:
            print("missing 'jid' or 'sub' in token payload")
            raise credentials_exception
    except JWTError as e:
        print("jwt decoding failed:", str(e))
        raise credentials_exception

    result = await db.execute(select(Session).where(Session.jid == jid))
    session = result.scalar_one_or_none()

    print("[get_user] Now:", datetime.utcnow())
    print("[get_user] token expire_at:", Session.expires_at)
    print("[get_user] session is_active:", Session.is_active)

    if not session or not session.is_active:
        print("session not found or session is inactive")
        raise credentials_exception

    if session.expires_at < datetime.utcnow():
        print("session is exxpired. Marking inactive")
        session.is_active = False
        await db.flush()
        raise credentials_exception

    result = await db.execute(select(User).where(User.user_id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        print("user not found")
        raise credentials_exception
    print("user authenticated: {user.mail}" )
    return user