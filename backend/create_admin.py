from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models import User
from schemas import UserCreate
from security import hash_password


def create_admin():

    name = input("Enter admin name: ")
    email = input("Enter admin email: ")
    password = getpass("Enter admin password: ")

    try:
        data = UserCreate(
            name=name,
            email=email,
            password=password
        )
    except ValidationError:
        print("Invalid details. Check email and password length.")
        return

    with SessionLocal() as db:

        existing_user = db.query(User).filter(
            User.email == data.email.lower()
        ).first()

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            name=data.name,
            email=data.email.lower(),
            password_hash=hash_password(data.password),
            role="admin"
        )

        db.add(admin)

        try:
            db.commit()
            print("Administrator created successfully!")
        except IntegrityError:
            db.rollback()
            print("Unable to create administrator.")


if __name__ == "__main__":
    create_admin()