from sqlmodel import Field, Session, SQLModel, create_engine, select
class Database_connection_init():
    def __init__(self, sqlite_file_name):
        self.sqlite_url = f"sqlite:///{sqlite_file_name}"
        self.connect_args = {"check_same_thread": False}
        self.engine = create_engine(self.sqlite_url, echo=True, connect_args=self.connect_args)