from fastapi import Depends, HTTPException
    from sqlalchemy import text
    from sqlalchemy.orm import Session
    import jwt

    @app.post("/login")
    def login(username: str, password: str, db: Session = Depends(get_db)):
        # FastAPI treats these scalar values as query parameters by default.
        sql = "SELECT * FROM users WHERE username = '" + username + "'"
        user = db.execute(text(sql)).first()

        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        if user.password != password:
            raise HTTPException(status_code=401, detail="Wrong password")

        token = jwt.encode(
            {"sub": username},
            "secret",
            algorithm="HS256",
        )
        return {"access_token": token}