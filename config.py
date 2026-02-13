import os
from dotenv import load_dotenv

load_dotenv()  # Loads variables from .env 

def get_env_variable(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is not set.")
    return value


class Config:
    def __init__(self):
        self.DB_PATH = get_env_variable("DB_PATH")
        self.HOST = get_env_variable("HOST")
        self.PORT = int(get_env_variable("PORT"))
