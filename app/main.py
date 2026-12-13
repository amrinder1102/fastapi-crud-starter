# app/main.py
from fastapi import FastAPI

from app.routers import books


def create_app() -> FastAPI:
    app = FastAPI(title="Simple Bookstore API")
    app.include_router(books.router)

    @app.get("/")
    def read_root():
        return {"message": "Welcome to the Bookstore API!"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    # Local dev: run `python -m scripts.init_db` once first to create tables.
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
