import logging
from typing import Dict, Any
from app.auth.security import hash_password, verify_password, create_access_token
from app.database import get_database
from app.schemas.auth import UserRegister, UserLogin

logger = logging.getLogger("app.services.auth")

# In-memory user store for standalone mode when MongoDB is not running
_in_memory_users: Dict[str, dict] = {}
ALLOWED_SELF_REGISTER_ROLES = {"researcher", "student"}


class AuthService:
    async def register_user(self, user_in: UserRegister) -> Dict[str, Any]:
        db = get_database()
        hashed_pwd = hash_password(user_in.password)
        requested_role = (user_in.role or "researcher").strip().lower()
        role = requested_role if requested_role in ALLOWED_SELF_REGISTER_ROLES else "researcher"

        if db is not None:
            existing = await db.users.find_one({"email": user_in.email})
            if existing:
                raise ValueError("User with this email already exists")

            user_doc = {
                "email": user_in.email,
                "full_name": user_in.full_name,
                "hashed_password": hashed_pwd,
                "role": role,
            }
            res = await db.users.insert_one(user_doc)
            user_id = str(res.inserted_id)
        else:
            if user_in.email in _in_memory_users:
                raise ValueError("User with this email already exists")
            user_doc = {
                "email": user_in.email,
                "full_name": user_in.full_name,
                "hashed_password": hashed_pwd,
                "role": role,
            }
            _in_memory_users[user_in.email] = user_doc
            user_id = user_in.email

        access_token = create_access_token(subject=user_in.email)
        return {
            "user": {
                "email": user_in.email,
                "full_name": user_in.full_name,
                "role": role,
            },
            "token": {
                "access_token": access_token,
                "token_type": "bearer"
            }
        }

    async def login_user(self, credentials: UserLogin) -> Dict[str, Any]:
        db = get_database()
        user = None

        if db is not None:
            user = await db.users.find_one({"email": credentials.email})
        else:
            user = _in_memory_users.get(credentials.email)

        if not user or not verify_password(credentials.password, user["hashed_password"]):
            raise ValueError("Invalid email or password")

        access_token = create_access_token(subject=user["email"])
        return {
            "user": {
                "email": user["email"],
                "full_name": user["full_name"],
                "role": user.get("role", "researcher")
            },
            "token": {
                "access_token": access_token,
                "token_type": "bearer"
            }
        }


auth_service = AuthService()
