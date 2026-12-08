from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.security import (
    create_access_token,
    get_current_user,
    require_agent,
    verify_password,
)


app = FastAPI(
    title="Ticket Management API",
    description="A ticket API with employee and agent access control",
    version="2.0.0",
)
AUTH_SCHEME = "bearer"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


def get_accessible_ticket(
    ticket_id: int,
    db: Session,
    current_user: models.User,
) -> models.Ticket:
    ticket = crud.get_ticket(db, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if current_user.role != "agent" and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this ticket",
        )

    return ticket


@app.post(
    "/users",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Users"],
)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_user(db, user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")


@app.post("/token", response_model=schemas.Token, tags=["Authentication"])
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
):
    user = db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if user is None or not verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

        return {
        "access_token": create_access_token(user.id),
        "token_type": AUTH_SCHEME,
    }


@app.get(
    "/users",
    response_model=list[schemas.UserResponse],
    tags=["Users"],
)
def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_agent),
):
    return crud.get_users(db, skip, limit)


@app.post(
    "/tickets",
    response_model=schemas.TicketResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tickets"],
)
def create_ticket(
    ticket: schemas.TicketCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.create_ticket(db, ticket, current_user.id)


@app.get(
    "/tickets",
    response_model=list[schemas.TicketResponse],
    tags=["Tickets"],
)
def get_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    ticket_status: schemas.TicketStatus | None = Query(default=None, alias="status"),
    priority: schemas.TicketPriority | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    owner_id = None if current_user.role == "agent" else current_user.id

    return crud.get_tickets(
        db,
        skip=skip,
        limit=limit,
        status=ticket_status,
        priority=priority,
        user_id=owner_id,
    )


@app.get(
    "/tickets/{ticket_id}",
    response_model=schemas.TicketResponse,
    tags=["Tickets"],
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_accessible_ticket(ticket_id, db, current_user)


@app.put(
    "/tickets/{ticket_id}",
    response_model=schemas.TicketResponse,
    tags=["Tickets"],
)
def update_ticket(
    ticket_id: int,
    updates: schemas.TicketUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    ticket = get_accessible_ticket(ticket_id, db, current_user)
    return crud.update_ticket(
        db,
        ticket,
        updates.model_dump(exclude_unset=True),
    )


@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tickets"],
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    ticket = get_accessible_ticket(ticket_id, db, current_user)
    crud.delete_ticket(db, ticket)


@app.post(
    "/tickets/{ticket_id}/comments",
    response_model=schemas.CommentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Comments"],
)
def create_comment(
    ticket_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    get_accessible_ticket(ticket_id, db, current_user)
    return crud.create_comment(db, comment, ticket_id, current_user.id)


@app.get(
    "/tickets/{ticket_id}/comments",
    response_model=list[schemas.CommentResponse],
    tags=["Comments"],
)
def get_comments(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    get_accessible_ticket(ticket_id, db, current_user)
    return crud.get_comments(db, ticket_id)