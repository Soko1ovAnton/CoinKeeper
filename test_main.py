from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine

from main import app, get_session
from models import Spending
from sqlalchemy.pool import StaticPool

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool, 
)

def get_test_session():
    with Session(engine) as session:
        yield session

app.dependency_overrides[get_session] = get_test_session

SQLModel.metadata.create_all(engine)

client = TestClient(app)
def test_making_transactions():
    succesfull_responce = client.post(
        "/Spending_history/",
        json={"category":"products", "amount": 10000., "place": "market"})
    assert succesfull_responce.status_code == 200

    unsuccesfull_responce = client.post(
        "/Spending_history/",
        json={"category":"", "amount": -2., "place": ""})
    assert unsuccesfull_responce.status_code == 400

def test_get_transactions_list():
    succesfull_responce = client.get("/Spending_history/")
    assert succesfull_responce.status_code == 200