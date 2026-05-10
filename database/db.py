from database.base import Base
from database.session import engine

# import semua model
from database.models import *


def init_db():
    Base.metadata.create_all(bind=engine)