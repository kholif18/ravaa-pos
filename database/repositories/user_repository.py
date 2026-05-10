from sqlalchemy.orm import Session
from sqlalchemy import select

from database.models.user import User


class UserRepository:

    @staticmethod
    def get_by_id(
        db: Session,
        user_id: int
    ) -> User | None:

        stmt = select(User).where(User.id == user_id)

        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_by_username(
        db: Session,
        username: str
    ) -> User | None:

        stmt = select(User).where(User.username == username)

        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def create(
        db: Session,
        **kwargs
    ) -> User:

        user = User(**kwargs)

        db.add(user)

        return user

    @staticmethod
    def get_all(
        db: Session
    ) -> list[User]:

        stmt = select(User).order_by(User.username)

        return list(
            db.execute(stmt).scalars().all()
        )