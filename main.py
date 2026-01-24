from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager
from models import Spending
from database import Database_connection_init
from sqlmodel import SQLModel, Session, select, func
from fastapi import HTTPException, Depends


def get_session():
    with Session(db.engine) as session:
        yield session

db = Database_connection_init("database.db")
@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(db.engine)
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/Spending_history/")
async def add_spending(new_spending: Spending, session: Session = Depends(get_session)):
    if session.get(Spending, new_spending.id):
        raise HTTPException(status_code=400, detail="spending with this id already exists")
        
    if not(0 < new_spending.amount < 10**10) or (not new_spending.category) or (not new_spending.place):
        raise HTTPException(status_code=400, detail="wrong data")
    session.add(new_spending)
    session.commit()
    session.refresh(new_spending)
    
    return new_spending

@app.get("/Spending_history/")
async def get_spending_list(category: str| None = None, session: Session = Depends(get_session)):
    
    if category is None   :
            sp_list = session.exec(select(Spending)).all()
    else:
        sp_list = session.exec(select(Spending).where(Spending.category == category)).all()
        if not sp_list:
                raise HTTPException(status_code=404, detail="specified category doesnt exists")
    return sp_list

@app.get("/Spending_history/{spending_id}/")
async def get_spending(spending_id: int, session: Session = Depends(get_session)):
    spending = session.get(Spending, spending_id)
    if not spending:
        raise HTTPException(status_code=404, detail="spending with this id doesnt exists")
    return spending

@app.delete("/Spending_history/{id}")
async def delete_spending_item(id: int, session: Session = Depends(get_session)):
    delete_statement = session.get(Spending, id)
    
    if not delete_statement:
        raise HTTPException(status_code=404, detail="spending with this id doesnt exists")
        
    session.delete(delete_statement)
    session.commit()

    return {"status": "ok", "message": f"Item {id} deleted"}

@app.put("/Spending_history/{spending_id}/")
async def update_category_by_id(spending_id: int, new_category: str, session: Session = Depends(get_session)):
    update_statement = session.get(Spending, spending_id)
    if not update_statement:
        raise HTTPException(status_code=404, detail="spending with this id doesnt exists")
    update_statement.category = new_category
    session.add(update_statement)
    session.commit()
    session.refresh(update_statement)
    return update_statement
    
@app.get("/analytics/sum")
async def get_expenses_sum(session: Session = Depends(get_session)):
    sum_statement = select(
        Spending.category,
        func.sum(Spending.amount).label("total_amount")    
    ).group_by(Spending.category)
    sums_by_categories = session.exec(sum_statement).all()

    return [{"category" : i[0], "amount" : i[1]} for i in sums_by_categories]