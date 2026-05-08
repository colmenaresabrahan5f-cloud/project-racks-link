from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from contextlib import contextmanager
from api.utils.env_keys import NAME_HOST, USER, PASSWORD, PORT, DATABASE

url_base = f'postgresql+psycopg2://{USER}:{PASSWORD}@{NAME_HOST}:{PORT}/{DATABASE}'

engine = create_engine(url_base)
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@contextmanager
def get_db():
    db = Session()
    try:
        yield db
    except:
        db.rollback()
        raise 'Error al conectar con la base de datos'
    finally:
        db.close()