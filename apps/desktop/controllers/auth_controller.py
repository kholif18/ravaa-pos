# apps/desktop/controllers/auth_controller.py

from core.config import DISABLE_AUTH
from database.session import SessionLocal

from database.repositories.user_repository import UserRepository


class AuthController:

    def login(
        self,
        username: str,
        password: str
    ) -> dict:

        db = SessionLocal()

        try:

            # =========================================
            # VALIDATION
            # =========================================

            if not username.strip():
                return {
                    "success": False,
                    "message": "Username is required",
                    "data": None
                }

            if not password.strip():
                return {
                    "success": False,
                    "message": "Password is required",
                    "data": None
                }

            # =========================================
            # DEV BYPASS AUTH (ONLY FOR DEVELOPMENT)
            # =========================================
            if DISABLE_AUTH:
                return {
                    "success": True,
                    "message": "Login bypassed (DEV MODE)",
                    "data": {
                        "id": "dev",
                        "username": username,
                        "full_name": "Developer",
                        "role_id": 1,
                        "role_name": "admin"
                    }
                }
            
            # =========================================
            # FIND USER
            # =========================================

            user = UserRepository.get_by_username(
                db=db,
                username=username
            )

            if not user:
                return {
                    "success": False,
                    "message": "Invalid username or password",
                    "data": None
                }

            # =========================================
            # VERIFY PASSWORD
            # =========================================
            # sementara plain text
            # nanti ganti bcrypt/passlib
            # =========================================

            if not user.verify_password(password):

                return {
                    "success": False,
                    "message": "Invalid username or password",
                    "data": None
                }

            # =========================================
            # USER ACTIVE CHECK
            # =========================================

            if hasattr(user, "is_active"):

                if not user.is_active:

                    return {
                        "success": False,
                        "message": "User account is inactive",
                        "data": None
                    }

            # =========================================
            # SUCCESS
            # =========================================

            return {
                "success": True,
                "message": "Login successful",
                "data": {
                    "id": user.id,
                    "username": user.username,
                    "full_name": getattr(user, "full_name", ""),
                    "role_id": getattr(user, "role_id", None),
                    "role_name": (
                        user.role.name
                        if hasattr(user, "role") and user.role
                        else None
                    )
                }
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()

    def logout(
        self
    ) -> dict:

        # nanti bisa dipakai untuk:
        # - clear session
        # - close shift
        # - remove token
        # - sync activity

        return {
            "success": True,
            "message": "Logout successful"
        }

    def get_user_profile(
        self,
        user_id: int
    ) -> dict:

        db = SessionLocal()

        try:

            user = UserRepository.get_by_id(
                db=db,
                user_id=user_id
            )

            if not user:

                return {
                    "success": False,
                    "message": "User not found",
                    "data": None
                }

            return {
                "success": True,
                "message": "User profile fetched successfully",
                "data": {
                    "id": user.id,
                    "username": user.username,
                    "full_name": getattr(user, "full_name", ""),
                    "email": getattr(user, "email", ""),
                    "role_id": getattr(user, "role_id", None),
                    "role_name": (
                        user.role.name
                        if hasattr(user, "role") and user.role
                        else None
                    )
                }
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()

    def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str
    ) -> dict:

        db = SessionLocal()

        try:

            user = UserRepository.get_by_id(
                db=db,
                user_id=user_id
            )

            if not user:

                return {
                    "success": False,
                    "message": "User not found",
                    "data": None
                }

            # =========================================
            # VERIFY OLD PASSWORD
            # =========================================

            if not user.verify_password(old_password):

                return {
                    "success": False,
                    "message": "Old password is incorrect",
                    "data": None
                }

            # =========================================
            # VALIDATE NEW PASSWORD
            # =========================================

            if len(new_password) < 6:

                return {
                    "success": False,
                    "message": "Password must be at least 6 characters",
                    "data": None
                }

            # =========================================
            # UPDATE PASSWORD
            # =========================================

            user.password_hash = new_password

            db.commit()

            return {
                "success": True,
                "message": "Password changed successfully",
                "data": None
            }

        except Exception as e:

            db.rollback()

            return {
                "success": False,
                "message": str(e),
                "data": None
            }

        finally:
            db.close()