from dotenv import load_dotenv
import urllib.parse
import os

load_dotenv()

ALGORITHM = os.getenv("ALGORITHM")
SECRET_KEY = os.getenv("SECRET_KEY")
NAME_HOST = os.getenv("NAME_HOST")
USER = urllib.parse.quote(os.getenv("USER"))
PASSWORD = urllib.parse.quote(os.getenv("PASSWORD"))
PORT = os.getenv("PORT")
DATABASE = os.getenv("DATABASE")
EMAIL = os.getenv("EMAIL")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")