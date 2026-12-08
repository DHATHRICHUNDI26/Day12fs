from getpass import getpass

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


def main():
    name = input("Agent name: ").strip()
    email = input("Agent email: ").strip().lower()
    password = getpass("Agent password (at least 12 characters): ")
    confirm = getpass("Confirm password: ")

    if len(password) < 12:
        raise SystemExit("Password must be at least 12 characters")
    if password != confirm:
        raise SystemExit("Passwords do not match")

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise SystemExit("That email already exists; choose another email")

        agent = User(
            name=name,
            email=email,
            hashed_password=hash_password(password),
            role="agent",
        )
        db.add(agent)
        db.commit()
        print("Agent account created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()