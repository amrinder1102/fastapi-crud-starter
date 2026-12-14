# Bookstore API (FastAPI CRUD Starter)

A small REST API for managing books, built with FastAPI and Pydantic. It's a learning project for the basics of FastAPI, and it's structured so it can grow toward production patterns.

## Features

- CRUD endpoints for books: list, get one, create, partial update, delete
- Optional filter on the list endpoint (`/books?available_only=true`)
- Request validation with Pydantic (empty titles and non-positive page counts are rejected with 422)
- Typed responses with `response_model`, which also drives the auto-generated docs
- Correct HTTP status codes: 200, 201 on create, 204 on delete, 404 when a book doesn't exist

## Project structure

```
fastapi-crud-starter/
├── app/                      # The application package
│   ├── __init__.py
│   ├── main.py               # App factory: creates the FastAPI app, includes routers
│   ├── db.py                 # Database URL and the get_conn dependency
│   ├── models.py             # Pydantic schemas: BookCreate, BookUpdate, BookRead
│   └── routers/
│       ├── __init__.py
│       └── books.py          # All /books endpoints, grouped with APIRouter
├── scripts/
│   └── init_db.py            # Creates the books table and seeds sample data (run once)
├── Dockerfile                # Builds the API image
├── docker-compose.yml        # API + PostgreSQL
├── .dockerignore
├── .gitignore
├── requirements.txt
└── README.md
```


## Running it locally

The app talks to PostgreSQL, so start just the database container first:

```bash
docker compose up -d db                 # Postgres on localhost:5433
# from the project folder, with the virtual environment active
pip install -r requirements.txt
python3 -m scripts.init_db                # creates the table and seeds sample books
uvicorn app.main:app --reload          # start the API
```

`DATABASE_URL` defaults to `postgresql://bookstore:bookstore@localhost:5433/bookstore`. Set it to point elsewhere.

## Running with Docker (PostgreSQL)

```bash
docker compose up --build -d   # builds the image, starts Postgres and the API
docker compose logs -f api     # watch the logs
docker compose down            # stop (data is kept in the pgdata volume)
docker compose down -v         # stop and delete the database volume
```

- API: http://127.0.0.1:8000 (docs at `/docs`)
- The `api` service reads `DATABASE_URL` from `docker-compose.yml`, pointing at the `db` service.
- On each start, the container runs `scripts.init_db` first, which is a no-op once the tables and data exist.

- API: http://127.0.0.1:8000
- Interactive docs (Swagger UI): http://127.0.0.1:8000/docs
- Alternative docs (ReDoc): http://127.0.0.1:8000/redoc

## Development workflow

This is the loop to follow when changing the project. It's also a good way to walk an interviewer through the codebase.

### Request flow

What happens when a client calls `POST /books`:

```mermaid
flowchart LR
    Client["Client<br/>(browser, curl)"] -->|"POST /books + JSON"| Main["app/main.py<br/>create_app()"]
    Main -->|"include_router"| Router["routers/books.py<br/>APIRouter prefix=/books"]
    Router --> Validate{"Pydantic validation<br/>BookCreate"}
    Validate -->|"invalid"| E422["422 Unprocessable Entity"]
    Validate -->|"valid"| Dep["Depends(get_conn)<br/>app/db.py"]
    Dep --> DB[("PostgreSQL<br/>books table")]
    DB -->|"INSERT ... RETURNING"| Resp["response_model=BookRead<br/>filters fields"]
    Resp -->|"201 Created + JSON"| Client
```

The same path applies to every endpoint. Only the schema and the SQL change.

### Request sequence (create a book)

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant F as FastAPI
    participant P as Pydantic (BookCreate)
    participant D as get_conn (db.py)
    participant DB as PostgreSQL

    C->>F: POST /books {title, author, pages}
    F->>P: validate body
    alt invalid (empty title, pages <= 0)
        P-->>F: errors
        F-->>C: 422 with details
    else valid
        P-->>F: BookCreate
        F->>D: open connection (per request)
        D->>DB: INSERT ... RETURNING id, ...
        DB-->>D: new row
        D-->>F: row (closed after response)
        F-->>C: 201 Created, BookRead JSON
    end
```

### Development loop

```mermaid
flowchart TD
    Start([Change needed]) --> Where{"Which layer?"}
    Where -->|"fields"| Models["app/models.py"]
    Where -->|"endpoint behavior"| Routers["app/routers/books.py"]
    Where -->|"new resource"| NewRouter["new router + include in main.py"]
    Where -->|"table schema"| Init["scripts/init_db.py"]
    Models --> Run["uvicorn app.main:app --reload"]
    Routers --> Run
    NewRouter --> Run
    Init --> Reinit["python3 -m scripts.init_db"]
    Reinit --> Run
    Run --> Check{"Works in /docs<br/>and curl?"}
    Check -->|"no"| Where
    Check -->|"yes"| Docker["docker compose up --build -d"]
    Docker --> Commit(["git commit"])
```

### Setup and check steps

**1. Set up once**
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
docker compose up -d db                  # Postgres on localhost:5433
python3 -m scripts.init_db                 # create the table and seed books
```

**2. Run the API with auto-reload**
```bash
uvicorn app.main:app --reload
```
`--reload` restarts the server when a file changes, so you don't need to stop and start it between edits.

**3. Make a change, in the right layer**
| You want to... | Edit |
|----------------|------|
| Add or change a field | `app/models.py` (update `BookCreate`, `BookUpdate` and `BookRead` together) and the SQL in `app/routers/books.py` |
| Change an endpoint's behavior or status code | `app/routers/books.py` |
| Add a new resource (for example, authors) | New file in `app/routers/`, included from `app/main.py` |
| Change the table schema | `CREATE TABLE` in `scripts/init_db.py` (see Known limitations: there are no migrations yet) |
| Change the database connection | `DATABASE_URL` in `app/db.py` or the environment |

**4. Check it in the browser or with curl**
Open http://127.0.0.1:8000/docs and use "Try it out", or:
```bash
curl -s http://127.0.0.1:8000/books
curl -s -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title": "The Pragmatic Programmer", "author": "Andy Hunt", "pages": 352}'
curl -s -X PATCH http://127.0.0.1:8000/books/1 \
  -H "Content-Type: application/json" -d '{"is_available": false}'
curl -i -X DELETE http://127.0.0.1:8000/books/1     # expect 204
```
Check both the success path and the error path: a missing id should return 404, and an empty title or `pages: 0` should return 422.

**5. Run it the way it will be deployed (Docker)**
```bash
docker compose up --build -d             # rebuilds the image with your changes
docker compose logs -f api
docker compose down                      # stops containers; data is kept
```
The Dockerfile starts the API with 2 workers, so anything that depends on a single process (in-memory state, for example) will behave differently here.

**6. Commit**
```bash
git status
git add -p                               # review each hunk before staging
git commit -m "Add pagination to list endpoint"
```

**Troubleshooting**
- **`connection refused` on port 5433**: the database container isn't running. Run `docker compose up -d db`.
- **Port 5432 vs 5433**: the API on your machine uses 5433 (the host port). Inside Docker the API connects to `db:5432`. Using the wrong port is the most common setup error.
- **Table doesn't exist**: run `python3 -m scripts.init_db`.
- **Data disappeared**: `docker compose down -v` deletes the `pgdata` volume. Use `down` without `-v` to keep it.
- **`books.db` in the repo** is an old SQLite file that the app does not use. It's safe to delete.

## Endpoints

| Method | Path                           | Description                     | Success |
|--------|--------------------------------|---------------------------------|---------|
| GET    | `/`                            | Welcome message                 | 200     |
| GET    | `/books`                       | List books (`?available_only=true` to filter) | 200 |
| GET    | `/books/{book_id}`             | Get one book                    | 200 / 404 |
| POST   | `/books`                       | Create a book (JSON body)       | 201 / 422 |
| PATCH  | `/books/{book_id}`             | Partially update a book (only sent fields change) | 200 / 404 / 422 |
| DELETE | `/books/{book_id}`             | Delete a book                   | 204 / 404 |

## Design decisions

- **Separate schemas per operation.** `BookCreate` has no `id`, because the server assigns it. `BookUpdate` makes every field optional, so PATCH can change one field at a time. `BookRead` adds the `id` to responses. A shared `BookBase` holds the common fields. Clients can never set an id, and responses always include one.
- **Partial updates.** PATCH uses `exclude_unset=True` to ignore fields the client didn't send, and `exclude_none=True` so a `null` value means "no change" instead of storing `None` in a required field.
- **Routers instead of one big file.** Each resource gets its own `APIRouter` in `app/routers/`. `app/main.py` only assembles the app, so adding a resource means adding a router, not editing a growing file.
- **App factory.** `create_app()` builds the app in one place. This makes it possible to create a fresh app per test, or to vary settings per environment.
- **Declarative validation.** Rules like `min_length=1` and `gt=0` live on the model, so FastAPI validates input before the handler runs.
- **Path prefix and tags.** `APIRouter(prefix="/books", tags=["books"])` keeps paths consistent and groups endpoints in the docs.

## Known limitations

These are deliberate simplifications for a learning project:

- **The table is created by a SQL script, not migrations.** `scripts/init_db.py` uses `CREATE TABLE IF NOT EXISTS`. Schema changes need a migration tool in a real project.
- **SQL is written by hand.** Simple and easy to read, but there's no ORM. Each query is a string in `app/routers/books.py`.
- **Demo credentials are in `docker-compose.yml`.** Move them to an env file or a secrets manager before any real deployment.
- **No full replacement (`PUT`).** Updates are partial only (`PATCH`).
- **No authentication or authorization.** Anyone can create or delete books.
- **No tests yet.**
- **Pagination isn't implemented.** The list endpoint returns every book.
- **Synchronous handlers.** Plain `def` functions run in FastAPI's threadpool, which is fine for this scale. Async database drivers come later.

## Interview talking points

**Q: Why FastAPI?**
It's built on type hints and Pydantic, so request validation, serialization, and API docs come from the same definitions. It's async-capable and performs well.

**Q: How does request validation work here?**
Each endpoint's parameters and body are typed. FastAPI parses the request and validates it against the Pydantic model. Invalid input returns a 422 response with details, before the handler runs.

**Q: Why separate `BookCreate`, `BookUpdate`, and `BookRead`?**
Each operation has different rules. Create requires every field and the server assigns the id. Update makes every field optional, so partial changes are valid. Read always includes the id. One model can't express all three, and reusing a single model would let clients set fields they shouldn't, like the id.

**Q: How does PATCH know which fields the client actually sent?**
Pydantic tracks which fields were set. `model_dump(exclude_unset=True)` returns only those, so a missing field is left alone. A field explicitly sent as `null` is dropped by `exclude_none=True`, which keeps required fields from becoming `None`.

**Q: Why not `PUT` as well?**
`PUT` replaces the whole resource, so the client must send every field. `PATCH` changes only what's sent. Most APIs use `PATCH` for ordinary edits and reserve `PUT` for full replacement. Supporting both is a reasonable extension.

**Q: What does `response_model` do?**
It filters and validates the outgoing data against the declared schema, and it documents the response shape in OpenAPI. Any extra fields in the returned object are dropped.

**Q: Why use `APIRouter`?**
It groups related routes so the app can be split by feature. Each router can have its own prefix, tags, and (later) dependencies. It's the standard way to organize a FastAPI project as it grows.

**Q: What's an app factory and why use one?**
A function that creates and configures the app. It makes testing and per-environment configuration easier, because each caller gets a fresh instance instead of importing a global.

**Q: Why return 201 on create and 204 on delete?**
201 Created signals that a resource was created. 204 No Content means success with no body, which fits delete. Using the right codes lets clients handle responses without parsing bodies.

**Q: How would you make this production-ready?**
Use a PostgreSQL database with migrations, add authentication (OAuth2 with JWT), write tests with pytest and the test client, add pagination, containerize with Docker, and run multiple workers behind a reverse proxy. The app is stateless apart from storage, so it can scale horizontally once storage is external.

**Q: What would you change first?**
Storage. Everything else, like auth, pagination, and tests, depends on having a persistent data layer.

## Next steps

1. Add a migration tool (Alembic, or raw migration files) instead of `CREATE TABLE IF NOT EXISTS`
2. Add pagination (`skip` and `limit`)
3. Write tests with pytest and the test client (override `get_db` to use a test database)
4. Add authentication
