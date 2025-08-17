from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import uuid4
from datetime import datetime
from app.database.db_model_v2 import User, Session
from app.dependencies.authenticate import get_current_user, oauth2_scheme
from jose import jwt
from app.database.db import get_db
from app.utils.security import hash_password, verify_password
from app.utils.jwt_handler import create_access_token, SECRET_KEY, ALGORITHM
from app.models.schemas import SignupRequest, LoginRequest, TokenResponse

router = APIRouter()

@router.post("/mockserver/signup", response_model=TokenResponse)
async def signup(payload: SignupRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.mail == payload.mail))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="User already exists")

    new_user = User(
        user_id=uuid4(),
        mail=payload.mail,
        password=hash_password(payload.password),
    )

    db.add(new_user)
    await db.flush()
    await db.refresh(new_user)

    token, jid, iat, exp = create_access_token(str(new_user.user_id), new_user.mail)

    session_entry = Session(
        jid=jid,
        user_id=new_user.user_id,
        issued_at=datetime.utcfromtimestamp(iat.timestamp()),
        expires_at=datetime.utcfromtimestamp(exp.timestamp()),
        is_active=True
    )

    db.add(session_entry)
    await db.flush()

    return TokenResponse(
        access_token=token,
        user_id=new_user.user_id,
        mail=new_user.mail,
    )

@router.post("/mockserver/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.mail == payload.mail))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token, jid, iat, exp = create_access_token(str(user.user_id), user.mail)

    session_entry = Session(
        jid=jid,
        user_id=user.user_id,
        issued_at=datetime.utcfromtimestamp(iat.timestamp()),
        expires_at=datetime.utcfromtimestamp(exp.timestamp()),
        is_active=True
    )

    db.add(session_entry)
    await db.flush()

    return TokenResponse(
        access_token=token,
        user_id=user.user_id,
        mail=user.mail,
    )

@router.post("/mockserver/logout")
async def logout(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    jid = payload.get("jid")
    user_id = payload.get("sub")

    result = await db.execute(select(Session).where(Session.jid == jid, Session.user_id == user_id))
    session_obj = result.scalar_one_or_none()


    if session_obj:
        session_obj.is_active = False
        await db.flush()
    return {"message": "Logout successful"}
 