from database.session import SessionLocal
from database.models.role import Role

from database.models.user import User


def seed_admin():

    db = SessionLocal()

    try:

        role = db.query(Role).filter(Role.name == "admin").first()

        if not role:
            raise Exception("Admin role not found")

        existing = (
            db.query(User)
            .filter(User.username == "admin")
            .first()
        )

        if existing:
            print("Admin already exists")
            return

        admin = User(
            full_name="Administrator",
            username="admin",
            password_hash="admin123",
            role_id=role.id,
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin created")

    finally:
        db.close()

def seed_roles():

    db = SessionLocal()

    try:

        admin_role = db.query(Role).filter(Role.name == "admin").first()

        if not admin_role:

            admin_role = Role(
                name="admin"
            )

            db.add(admin_role)
            db.commit()

        return admin_role

    finally:
        db.close()