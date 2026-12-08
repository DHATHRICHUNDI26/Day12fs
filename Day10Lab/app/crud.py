from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.security import hash_password


def create_user(db: Session, user: schemas.UserCreate):
    user_data = user.model_dump(exclude={"password"})
    db_user = models.User(
        **user_data,
        hashed_password=hash_password(user.password),
        role="employee",
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_users(db: Session, skip: int = 0, limit: int = 10):
    return db.scalars(
        select(models.User).offset(skip).limit(limit)
    ).all()


def create_ticket(db: Session, ticket: schemas.TicketCreate, user_id: int):
    db_ticket = models.Ticket(
        **ticket.model_dump(mode="json"),
        user_id=user_id,
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket


def get_tickets(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    status=None,
    priority=None,
    user_id: int | None = None,
):
    query = select(models.Ticket)

    if user_id is not None:
        query = query.where(models.Ticket.user_id == user_id)
    if status is not None:
        query = query.where(models.Ticket.status == status.value)
    if priority is not None:
        query = query.where(models.Ticket.priority == priority.value)

    query = query.offset(skip).limit(limit)
    return db.scalars(query).all()


def get_ticket(db: Session, ticket_id: int):
    return db.get(models.Ticket, ticket_id)


def update_ticket(db: Session, db_ticket: models.Ticket, updates: dict):
    for key, value in updates.items():
        if value is not None:
            setattr(
                db_ticket,
                key,
                value.value if hasattr(value, "value") else value,
            )

    db.commit()
    db.refresh(db_ticket)
    return db_ticket


def delete_ticket(db: Session, db_ticket: models.Ticket):
    db.delete(db_ticket)
    db.commit()


def create_comment(
    db: Session,
    comment: schemas.CommentCreate,
    ticket_id: int,
    user_id: int,
):
    db_comment = models.Comment(
        content=comment.content,
        ticket_id=ticket_id,
        user_id=user_id,
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def get_comments(db: Session, ticket_id: int):
    return db.scalars(
        select(models.Comment).where(models.Comment.ticket_id == ticket_id)
    ).all()