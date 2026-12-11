from datetime import datetime, timedelta, timezone
import secrets
import uuid
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool
from app.database import get_session
from app.models.user import User
from app.services.security import hash_password, verify_password, token_hash

router = APIRouter(prefix='/auth', tags=['auth'])
bearer = HTTPBearer(auto_error=False)

class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    expires_in: int = 86400

async def issue_token(user: User, session: AsyncSession) -> TokenResponse:
    token = secrets.token_urlsafe(32)
    user.token_hash = token_hash(token)
    user.token_expires = datetime.now(timezone.utc) + timedelta(days=1)
    await session.commit()
    return TokenResponse(access_token=token)

@router.post('/register', response_model=TokenResponse, status_code=201)
async def register(data: Credentials, session: AsyncSession = Depends(get_session)):
    email = str(data.email).casefold()
    user = User(email=email, device_id=str(uuid.uuid4()), password_hash=await run_in_threadpool(hash_password, data.password))
    session.add(user)
    try:
        return await issue_token(user, session)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(409, 'Email already registered')

@router.post('/login', response_model=TokenResponse)
async def login(data: Credentials, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.email == str(data.email).casefold()))
    if not user or not user.password_hash:
        await run_in_threadpool(hash_password, data.password)
        raise HTTPException(401, 'Invalid email or password')
    if not await run_in_threadpool(verify_password, data.password, user.password_hash):
        raise HTTPException(401, 'Invalid email or password')
    return await issue_token(user, session)

async def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), session: AsyncSession = Depends(get_session)) -> User:
    if credentials:
        user = await session.scalar(select(User).where(User.token_hash == token_hash(credentials.credentials), User.token_expires > datetime.now(timezone.utc), User.email.is_not(None)))
        if user:
            return user
    raise HTTPException(401, 'Authentication required', headers={'WWW-Authenticate': 'Bearer'})

@router.post('/logout', status_code=204)
async def logout(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    user.token_hash = None
    user.token_expires = None
    await session.commit()
    return Response(status_code=204)
