# Tutorial 2: FastAPI - Modern Python Web Framework

FastAPI is a high-performance web framework for building APIs with Python. This tutorial covers everything you need to understand the Resonance Graph backend.

---

## Table of Contents

1. [What is FastAPI?](#what-is-fastapi)
2. [Comparison to Java Spring](#comparison-to-java-spring)
3. [Hello World](#hello-world)
4. [Route Parameters](#route-parameters)
5. [Request/Response with Pydantic](#requestresponse-with-pydantic)
6. [Dependency Injection](#dependency-injection)
7. [Async Endpoints](#async-endpoints)
8. [Error Handling](#error-handling)
9. [Middleware](#middleware)
10. [Practice Exercises](#practice-exercises)

---

## What is FastAPI?

FastAPI is a web framework for building APIs (like Spring Boot for Java, or Express for Node.js).

### Key Features

| Feature | Description |
|---------|-------------|
| **Fast** | One of the fastest Python frameworks (comparable to Go/Node.js) |
| **Type-safe** | Uses Python type hints for automatic validation |
| **Auto-documented** | Generates OpenAPI (Swagger) docs automatically |
| **Async-first** | Built on ASGI (async server interface) |
| **Modern** | Uses latest Python features |

### How It Works

```
HTTP Request → Uvicorn (ASGI Server) → FastAPI → Your Function → Response
                                         ↓
                              Automatic validation
                              Automatic docs
                              Automatic serialization
```

---

## Comparison to Java Spring

If you know Spring Boot, here's how concepts map:

| Concept | Spring Boot | FastAPI |
|---------|-------------|---------|
| Annotations | `@RestController` | `@app.get()` decorator |
| Request body | `@RequestBody` | Type hint with Pydantic model |
| Path params | `@PathVariable` | Function parameter |
| Query params | `@RequestParam` | Function parameter with default |
| Validation | Bean Validation (`@NotNull`) | Pydantic (automatic) |
| Dependency Injection | `@Autowired` | `Depends()` |
| Server | Embedded Tomcat | Uvicorn (ASGI) |
| Config | application.properties | Pydantic Settings / .env |

### Side-by-Side Example

**Spring Boot (Java):**
```java
@RestController
@RequestMapping("/api/users")
public class UserController {

    @Autowired
    private UserService userService;

    @GetMapping("/{id}")
    public User getUser(@PathVariable Long id) {
        return userService.findById(id);
    }

    @PostMapping
    public User createUser(@RequestBody @Valid UserDTO dto) {
        return userService.create(dto);
    }
}
```

**FastAPI (Python):**
```python
from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI()

class UserDTO(BaseModel):
    name: str
    email: str

@app.get("/api/users/{id}")
def get_user(id: int, user_service = Depends(get_user_service)):
    return user_service.find_by_id(id)

@app.post("/api/users")
def create_user(dto: UserDTO, user_service = Depends(get_user_service)):
    return user_service.create(dto)
```

---

## Hello World

### Step 1: Create the Application

```python
# main.py
from fastapi import FastAPI

# Create the application instance
app = FastAPI(
    title="My API",
    description="A simple API example",
    version="1.0.0"
)

# Define a route
@app.get("/")
def read_root():
    """Root endpoint that returns a greeting."""
    return {"message": "Hello, World"}

@app.get("/items/{item_id}")
def read_item(item_id: int, q: str = None):
    """
    Get an item by ID.

    - **item_id**: The ID of the item (required, must be integer)
    - **q**: Optional query parameter
    """
    return {"item_id": item_id, "query": q}
```

### Step 2: Run the Server

```bash
# Install dependencies
pip install fastapi uvicorn

# Run the server
uvicorn main:app --reload

# Output:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Started reloader process
```

### Step 3: Test It

```bash
# Test root endpoint
curl http://localhost:8000/
# {"message":"Hello, World"}

# Test with path parameter
curl http://localhost:8000/items/42
# {"item_id":42,"query":null}

# Test with query parameter
curl "http://localhost:8000/items/42?q=search"
# {"item_id":42,"query":"search"}
```

### Step 4: Explore Auto-Generated Docs

Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Route Parameters

### Path Parameters

```python
@app.get("/users/{user_id}")
def get_user(user_id: int):
    """Path parameter is part of the URL."""
    return {"user_id": user_id}

# GET /users/123 → {"user_id": 123}
# GET /users/abc → 422 Validation Error (not an integer)
```

### Query Parameters

```python
@app.get("/items/")
def list_items(skip: int = 0, limit: int = 10):
    """Query parameters come after ? in the URL."""
    return {"skip": skip, "limit": limit}

# GET /items/ → {"skip": 0, "limit": 10}
# GET /items/?skip=20 → {"skip": 20, "limit": 10}
# GET /items/?skip=20&limit=5 → {"skip": 20, "limit": 5}
```

### Required vs Optional

```python
from typing import Optional

@app.get("/search/")
def search(
    q: str,                    # Required (no default)
    page: int = 1,             # Optional with default
    limit: Optional[int] = None  # Optional, can be None
):
    return {"q": q, "page": page, "limit": limit}

# GET /search/?q=hello → {"q": "hello", "page": 1, "limit": null}
# GET /search/ → 422 Error (q is required)
```

### Path Parameter Validation

```python
from fastapi import Path

@app.get("/items/{item_id}")
def get_item(
    item_id: int = Path(..., ge=1, le=1000, description="Item ID between 1-1000")
):
    return {"item_id": item_id}

# GET /items/0 → 422 Error (must be >= 1)
# GET /items/1001 → 422 Error (must be <= 1000)
```

### Query Parameter Validation

```python
from fastapi import Query

@app.get("/search/")
def search(
    q: str = Query(..., min_length=3, max_length=50),
    limit: int = Query(10, ge=1, le=100)
):
    return {"q": q, "limit": limit}

# GET /search/?q=ab → 422 Error (q too short)
# GET /search/?q=hello&limit=200 → 422 Error (limit too high)
```

---

## Request/Response with Pydantic

### Request Body Models

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional

app = FastAPI()

class Item(BaseModel):
    """Request body model with validation."""
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    tags: List[str] = []
    description: Optional[str] = None

    @field_validator('name')
    @classmethod
    def name_must_be_capitalized(cls, v):
        if not v[0].isupper():
            raise ValueError('Name must start with capital letter')
        return v

@app.post("/items/")
def create_item(item: Item):
    """
    FastAPI automatically:
    1. Parses JSON body into Item object
    2. Validates all fields
    3. Returns 422 error if validation fails
    """
    return {"name": item.name, "price": item.price}
```

### Response Models

```python
class ItemResponse(BaseModel):
    """Response model - controls what's returned."""
    id: int
    name: str
    price: float

class ItemCreate(BaseModel):
    """Request model - what user sends."""
    name: str
    price: float

@app.post("/items/", response_model=ItemResponse)
def create_item(item: ItemCreate):
    """
    response_model ensures:
    1. Only specified fields are returned
    2. Response is validated
    3. Documentation shows correct schema
    """
    # Simulate database creation
    return ItemResponse(id=1, name=item.name, price=item.price)
```

### Nested Models

```python
class Address(BaseModel):
    street: str
    city: str
    country: str

class User(BaseModel):
    name: str
    email: str
    address: Address  # Nested model
    tags: List[str] = []

@app.post("/users/")
def create_user(user: User):
    return user

# Request body:
# {
#     "name": "Alice",
#     "email": "alice@example.com",
#     "address": {
#         "street": "123 Main St",
#         "city": "NYC",
#         "country": "USA"
#     },
#     "tags": ["admin", "verified"]
# }
```

---

## Dependency Injection

FastAPI's DI is simpler than Spring's `@Autowired`:

### Basic Dependency

```python
from fastapi import Depends

def get_database():
    """Dependency: provides database connection."""
    db = DatabaseConnection()
    try:
        yield db  # Provide the dependency
    finally:
        db.close()  # Cleanup after request

@app.get("/users/")
def get_users(db = Depends(get_database)):
    """db is automatically injected."""
    return db.query("SELECT * FROM users")
```

### Dependency with Parameters

```python
def get_pagination(skip: int = 0, limit: int = 10):
    """Reusable pagination dependency."""
    return {"skip": skip, "limit": limit}

@app.get("/users/")
def list_users(pagination = Depends(get_pagination)):
    skip = pagination["skip"]
    limit = pagination["limit"]
    return {"users": [], "skip": skip, "limit": limit}

@app.get("/items/")
def list_items(pagination = Depends(get_pagination)):
    # Same pagination logic reused!
    return {"items": [], **pagination}
```

### Class-Based Dependencies

```python
class CommonQueryParams:
    """Class-based dependency for complex logic."""

    def __init__(self, q: str = None, skip: int = 0, limit: int = 10):
        self.q = q
        self.skip = skip
        self.limit = limit

@app.get("/search/")
def search(commons: CommonQueryParams = Depends()):
    return {
        "query": commons.q,
        "skip": commons.skip,
        "limit": commons.limit
    }
```

### Dependency Chain

```python
def get_database():
    return DatabaseConnection()

def get_user_repository(db = Depends(get_database)):
    """Depends on database."""
    return UserRepository(db)

def get_user_service(repo = Depends(get_user_repository)):
    """Depends on repository."""
    return UserService(repo)

@app.get("/users/{user_id}")
def get_user(user_id: int, service = Depends(get_user_service)):
    """Gets the fully constructed service."""
    return service.find_by_id(user_id)
```

### Comparison: Spring vs FastAPI DI

**Spring Boot:**
```java
@Service
public class UserService {
    @Autowired
    private UserRepository repository;
}

@RestController
public class UserController {
    @Autowired
    private UserService userService;

    @GetMapping("/users/{id}")
    public User getUser(@PathVariable Long id) {
        return userService.findById(id);
    }
}
```

**FastAPI:**
```python
def get_repository():
    return UserRepository()

def get_user_service(repo = Depends(get_repository)):
    return UserService(repo)

@app.get("/users/{id}")
def get_user(id: int, service = Depends(get_user_service)):
    return service.find_by_id(id)
```

---

## Async Endpoints

### When to Use Async

```python
# Sync endpoint - for CPU-bound or simple operations
@app.get("/sync")
def sync_endpoint():
    result = compute_something()  # CPU work
    return {"result": result}

# Async endpoint - for I/O-bound operations
@app.get("/async")
async def async_endpoint():
    result = await fetch_from_api()  # Network I/O
    return {"result": result}
```

### Rule of Thumb

| Operation Type | Use | Why |
|----------------|-----|-----|
| HTTP requests | `async def` + `await` | Network I/O |
| Database queries | `async def` + `await` | Network I/O |
| File operations | `async def` + `await` | Disk I/O |
| CPU computation | `def` (sync) | Doesn't yield; would block event loop |
| Simple operations | `def` (sync) | Simpler code, no benefit from async |

### Async Example with httpx

```python
import httpx

@app.get("/weather/{city}")
async def get_weather(city: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.weather.com/{city}"
        )
        return response.json()
```

### Concurrent Operations

```python
import asyncio
import httpx

@app.get("/dashboard")
async def get_dashboard():
    async with httpx.AsyncClient() as client:
        # Run all three requests concurrently
        users, orders, stats = await asyncio.gather(
            client.get("https://api.example.com/users"),
            client.get("https://api.example.com/orders"),
            client.get("https://api.example.com/stats")
        )

    return {
        "users": users.json(),
        "orders": orders.json(),
        "stats": stats.json()
    }
```

---

## Error Handling

### HTTP Exceptions

```python
from fastapi import HTTPException

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = database.get(user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return user
```

### Custom Exception Handlers

```python
from fastapi import Request
from fastapi.responses import JSONResponse

class UserNotFoundError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id

@app.exception_handler(UserNotFoundError)
async def user_not_found_handler(request: Request, exc: UserNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": f"User {exc.user_id} not found"}
    )

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = database.get(user_id)
    if not user:
        raise UserNotFoundError(user_id)
    return user
```

### Validation Error Format

When validation fails, FastAPI returns:

```json
{
    "detail": [
        {
            "loc": ["body", "price"],
            "msg": "value is not a valid float",
            "type": "type_error.float"
        }
    ]
}
```

---

## Middleware

### Built-in CORS Middleware

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Custom Middleware

```python
import time
from fastapi import Request

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add X-Process-Time header to all responses."""
    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

### Logging Middleware

```python
import logging

logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")

    response = await call_next(request)

    logger.info(f"Response: {response.status_code}")
    return response
```

---

## Practice Exercises

### Exercise 1: Basic CRUD API

Create a simple todo API with:
- `GET /todos` - List all todos
- `GET /todos/{id}` - Get one todo
- `POST /todos` - Create todo
- `DELETE /todos/{id}` - Delete todo

```python
# Your code here

# Expected:
# POST /todos {"title": "Buy milk"} → {"id": 1, "title": "Buy milk", "done": false}
# GET /todos → [{"id": 1, "title": "Buy milk", "done": false}]
```

<details>
<summary>Solution</summary>

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI()

class TodoCreate(BaseModel):
    title: str

class Todo(BaseModel):
    id: int
    title: str
    done: bool = False

todos: List[Todo] = []
next_id = 1

@app.get("/todos", response_model=List[Todo])
def list_todos():
    return todos

@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")

@app.post("/todos", response_model=Todo)
def create_todo(todo: TodoCreate):
    global next_id
    new_todo = Todo(id=next_id, title=todo.title)
    todos.append(new_todo)
    next_id += 1
    return new_todo

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    for i, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(i)
            return {"message": "Deleted"}
    raise HTTPException(status_code=404, detail="Todo not found")
```
</details>

### Exercise 2: Dependency Injection

Create a dependency that provides a "current user" based on an API key header.

```python
# Your code here

# Expected:
# GET /profile (with header "X-API-Key: user123") → {"user": "user123"}
# GET /profile (without header) → 401 Unauthorized
```

<details>
<summary>Solution</summary>

```python
from fastapi import FastAPI, Depends, HTTPException, Header

app = FastAPI()

def get_current_user(x_api_key: str = Header(...)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key required")
    # In real app, you'd validate the key against a database
    return {"user": x_api_key}

@app.get("/profile")
def get_profile(current_user = Depends(get_current_user)):
    return current_user
```
</details>

### Exercise 3: Async Endpoint

Create an async endpoint that fetches data from multiple URLs concurrently.

```python
# Your code here

# Expected:
# GET /aggregate → {"results": [...data from multiple sources...]}
```

<details>
<summary>Solution</summary>

```python
import asyncio
import httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/aggregate")
async def aggregate_data():
    urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://jsonplaceholder.typicode.com/posts/2",
        "https://jsonplaceholder.typicode.com/posts/3"
    ]

    async with httpx.AsyncClient() as client:
        tasks = [client.get(url) for url in urls]
        responses = await asyncio.gather(*tasks)

    results = [r.json() for r in responses]
    return {"results": results}
```
</details>

---

## Next Steps

Now that you understand FastAPI, continue to:
- [Tutorial 3: Uvicorn ASGI Server](./03-uvicorn-asgi-server.md)
- [Tutorial 4: Pydantic Data Validation](./04-pydantic-validation.md)
