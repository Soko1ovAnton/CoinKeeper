from sqlmodel import Field, SQLModel

class Spending(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    category: str
    amount: float
    place: str | None = None