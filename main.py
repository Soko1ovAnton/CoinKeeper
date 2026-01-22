from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager
from sqlmodel import Field, Session, SQLModel, create_engine, select


class Spending(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    category: str
    amount: float
    place: str | None = None

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)

@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/Spending_history/")
async def add_spending(new_spending: Spending):
    with Session(engine) as session:
        session.add(new_spending)
        session.commit()
        session.refresh(new_spending)
    return new_spending

@app.get("/Spending_history/")
async def get_spending_list():
    with Session(engine) as session:
        heroes = session.exec(select(Spending)).all()
    return heroes

@app.delete("/Spending_history/")
async def delete_spending_item(id: int):
    with Session(engine) as session:
        delete_statement = select(Spending).where(Spending.id == id)
        res = session.exec(delete_statement)
        spending_to_delete = res.one()

        session.delete(spending_to_delete)
        session.commit()