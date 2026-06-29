from database import db
from src.app import create_app
from src.config import settings


app = create_app()


if __name__ == "__main__":
    app.run(debug=settings.DEBUG, host=settings.HOST, port=settings.PORT)
