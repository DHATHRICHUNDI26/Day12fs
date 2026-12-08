

from app.database import SessionLocal
from app.models import User, Ticket, Comment


def seed_data():
    db = SessionLocal()

    try:
        # Create synthetic users
        users_data = [
            {"name": "Rahul Sharma", "email": "rahul@example.com"},
            {"name": "Priya Reddy", "email": "priya@example.com"},
            {"name": "Arjun Kumar", "email": "arjun@example.com"},
        ]

        users = {}

        for user_data in users_data:
            user = db.query(User).filter(
                User.email == user_data["email"]
            ).first()

            if not user:
                user = User(**user_data)
                db.add(user)
                db.flush()

            users[user.email] = user

        # Create synthetic tickets
        tickets_data = [
            {
                "title": "Login issue",
                "description": "Unable to login to the portal",
                "status": "open",
                "priority": "high",
                "user_email": "rahul@example.com",
            },
            {
                "title": "Email notification issue",
                "description": "Not receiving email notifications",
                "status": "in_progress",
                "priority": "medium",
                "user_email": "priya@example.com",
            },
            {
                "title": "Network connectivity",
                "description": "Internet connection is unstable",
                "status": "closed",
                "priority": "low",
                "user_email": "arjun@example.com",
            },
        ]

        tickets = {}

        for ticket_data in tickets_data:
            user = users[ticket_data["user_email"]]

            ticket = db.query(Ticket).filter(
                Ticket.title == ticket_data["title"],
                Ticket.user_id == user.id,
            ).first()

            if not ticket:
                ticket = Ticket(
                    title=ticket_data["title"],
                    description=ticket_data["description"],
                    status=ticket_data["status"],
                    priority=ticket_data["priority"],
                    user_id=user.id,
                )
                db.add(ticket)
                db.flush()

            tickets[ticket.title] = ticket

        # Create synthetic comments
        comments_data = [
            {
                "content": "Please investigate this issue.",
                "ticket_title": "Login issue",
                "user_email": "rahul@example.com",
            },
            {
                "content": "The issue is currently being investigated.",
                "ticket_title": "Email notification issue",
                "user_email": "priya@example.com",
            },
            {
                "content": "The connectivity issue has been resolved.",
                "ticket_title": "Network connectivity",
                "user_email": "arjun@example.com",
            },
        ]

        for comment_data in comments_data:
            ticket = tickets[comment_data["ticket_title"]]
            user = users[comment_data["user_email"]]

            existing = db.query(Comment).filter(
                Comment.content == comment_data["content"],
                Comment.ticket_id == ticket.id,
                Comment.user_id == user.id,
            ).first()

            if not existing:
                comment = Comment(
                    content=comment_data["content"],
                    ticket_id=ticket.id,
                    user_id=user.id,
                )
                db.add(comment)

        db.commit()
        print("Synthetic seed data inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
