# Bookstore API (FastAPI CRUD Starter)

A small REST API for managing books, built with FastAPI and Pydantic. It's a learning project for the basics of FastAPI, and it's structured so it can grow toward production patterns.

## Features

- CRUD endpoints for books: list, get one, create, delete
- Optional filter on the list endpoint (`/books?available_only=true`)
- Request validation with Pydantic (empty titles and non-positive page counts are rejected with 422)
- Typed responses with `response_model`, which also drives the auto-generated docs
- Correct HTTP status codes: 200, 201 on create, 204 on delete, 404 when a book doesn't exist

## Project structure

```
fastapi-crud-starter/
├── main.py            # App factory: creates the FastAPI app and includes routers
├── models.py          # Pydantic models: BookCreate (input) and Book (output, adds id)
├── routers/
│   └── books.py       # All /books endpoints, grouped with APIRouter
└── requirements.txt
```

## Running it

```bash
# from the project folder, with the virtual environment active
pip install -r requirements.txt
python3 main.py
```

- API: http://127.0.0.1:8000
- Interactive docs (Swagger UI): http://127.0.0.1:8000/docs
- Alternative docs (ReDoc): http://127.0.0.1:8000/redoc

## Endpoints

| Method | Path                           | Description                     | Success |
|--------|--------------------------------|---------------------------------|---------|
| GET    | `/`                            | Welcome message                 | 200     |
| GET    | `/books`                       | List books (`?available_only=true` to filter) | 200 |
| GET    | `/books/{book_id}`             | Get one book                    | 200 / 404 |
| POST   | `/books`                       | Create a book (JSON body)       | 201 / 422 |
| DELETE | `/books/{book_id}`             | Delete a book                   | 204 / 404 |

## Design decisions

- **Separate input and output models.** `BookCreate` has no `id`, because the server assigns it. `Book` extends it with `id`. Clients can never set an id, and responses always include one.
- **Routers instead of one big file.** Each resource gets its own `APIRouter` in `routers/`. `main.py` only assembles the app, so adding a resource means adding a router, not editing a growing file.
- **App factory.** `create_app()` builds the app in one place. This makes it possible to create a fresh app per test, or to vary settings per environment.
- **Declarative validation.** Rules like `min_length=1` and `gt=0` live on the model, so FastAPI validates input before the handler runs.
- **Path prefix and tags.** `APIRouter(prefix="/books", tags=["books"])` keeps paths consistent and groups endpoints in the docs.

## Known limitations

These are deliberate simplifications for a learning project:

- **Data is in memory.** A module-level list, so it resets on restart and isn't safe across multiple worker processes. The next step is a real database.
- **No update endpoint.** There's no `PUT` or `PATCH` yet.
- **No authentication or authorization.** Anyone can create or delete books.
- **No tests yet.**
- **Pagination isn't implemented.** The list endpoint returns every book.
- **Synchronous handlers.** Plain `def` functions run in FastAPI's threadpool, which is fine for in-memory data.

## Interview talking points

**Q: Why FastAPI?**
It's built on type hints and Pydantic, so request validation, serialization, and API docs come from the same definitions. It's async-capable and performs well.

**Q: How does request validation work here?**
Each endpoint's parameters and body are typed. FastAPI parses the request and validates it against the Pydantic model. Invalid input returns a 422 response with details, before the handler runs.

**Q: Why two models, `BookCreate` and `Book`?**
They represent different things. Input shouldn't include a server-generated id, and the response should always include one. Separating them prevents clients from overwriting fields they shouldn't control. The same reasoning applies to a future `BookUpdate` with all fields optional.

**Q: What does `response_model` do?**
It filters and validates the outgoing data against the declared schema, and it documents the response shape in OpenAPI. Any extra fields in the returned object are dropped.

**Q: Why use `APIRouter`?**
It groups related routes so the app can be split by feature. Each router can have its own prefix, tags, and (later) dependencies. It's the standard way to organize a FastAPI project as it grows.

**Q: What's an app factory and why use one?**
A function that creates and configures the app. It makes testing and per-environment configuration easier, because each caller gets a fresh instance instead of importing a global.

**Q: Why return 201 on create and 204 on delete?**
201 Created signals that a resource was created. 204 No Content means success with no body, which fits delete. Using the right codes lets clients handle responses without parsing bodies.

**Q: How would you make this production-ready?**
Replace the in-memory list with a database (SQLAlchemy plus Alembic migrations), add authentication (OAuth2 with JWT), write tests with pytest and the test client, add pagination, containerize with Docker, and run multiple workers behind a reverse proxy. The app is stateless apart from storage, so it can scale horizontally once storage is external.

**Q: What would you change first?**
Storage. Everything else, like auth, pagination, and tests, depends on having a persistent data layer.

## Next steps

1. Add `PUT`/`PATCH` for updates, using `exclude_unset=True` for partial updates
2. Add pagination (`skip` and `limit`)
3. Move storage to SQLite, then PostgreSQL
4. Write tests with pytest and the test client
5. Add authentication
