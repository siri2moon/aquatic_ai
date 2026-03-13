from pydantic import BaseModel


class FirebaseUser(BaseModel):
    uid: str
    email: str | None = None
    name: str | None = None
    picture: str | None = None
