# Tutorial 4: Pydantic - Data Validation

Pydantic is a data validation library that uses Python type hints. It's the backbone of FastAPI's request/response handling.

---

## Table of Contents

1. [What is Pydantic?](#what-is-pydantic)
2. [Basic Usage](#basic-usage)
3. [Field Validation](#field-validation)
4. [Custom Validators](#custom-validators)
5. [Nested Models](#nested-models)
6. [Pydantic Settings](#pydantic-settings)
7. [Common Patterns](#common-patterns)
8. [Practice Exercises](#practice-exercises)

---

## What is Pydantic?

Pydantic is a data validation library that uses Python type hints. Think of it as:
- Java's Bean Validation (`@NotNull`, `@Size`, etc.)
- But automatic based on type hints
- With JSON serialization built-in

### Why Pydantic?

| Feature | Without Pydantic | With Pydantic |
|---------|------------------|---------------|
| Parse JSON | Manual dict access | Automatic |
| Validate types | Manual if/isinstance | Automatic |
| Validate values | Manual if checks | Declarative |
| Error messages | Write yourself | Automatic, detailed |
| Serialize to JSON | json.dumps() | Built-in |
| Documentation | Separate | Auto-generated |

### Comparison to Java

**Java with Bean Validation:**
```java
public class User {
    @NotNull
    @Size(min = 1, max = 100)
    private String name;

    @NotNull
    @Email
    private String email;

    @Min(0)
    @Max(150)
    private Integer age;

    // Getters, setters, constructors...
}
```

**Python with Pydantic:**
```python
from pydantic import BaseModel, Field, EmailStr

class User(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=0, le=150)
```

---

## Basic Usage

### Creating Models

```python
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class User(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int] = None       # Optional with default None
    tags: List[str] = []            # Optional with default empty list
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Creating instances

# Option 1: Keyword arguments
user1 = User(id=1, name="Alice", email="alice@example.com")

# Option 2: From dictionary
data = {"id": 2, "name": "Bob", "email": "bob@example.com", "age": 30}
user2 = User(**data)  # ** unpacks dict as keyword arguments

# Option 3: model_validate (Pydantic v2)
user3 = User.model_validate(data)
```

### Accessing Data

```python
user = User(id=1, name="Alice", email="alice@example.com")

# Access attributes
print(user.id)       # 1
print(user.name)     # "Alice"
print(user.email)    # "alice@example.com"
print(user.age)      # None (default)
print(user.tags)     # [] (default)
```

### Converting to Dict/JSON

```python
user = User(id=1, name="Alice", email="alice@example.com")

# To dictionary
user_dict = user.model_dump()
print(user_dict)
# {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'age': None, 'tags': [], 'created_at': ...}

# To JSON string
user_json = user.model_dump_json()
print(user_json)
# '{"id":1,"name":"Alice","email":"alice@example.com","age":null,"tags":[],...}'

# Exclude None values
user_dict = user.model_dump(exclude_none=True)
# {'id': 1, 'name': 'Alice', 'email': 'alice@example.com', 'tags': [], 'created_at': ...}

# Include only specific fields
user_dict = user.model_dump(include={'id', 'name'})
# {'id': 1, 'name': 'Alice'}
```

### Type Coercion

Pydantic automatically converts compatible types:

```python
class Item(BaseModel):
    id: int
    price: float
    active: bool

# String "123" is coerced to int 123
item = Item(id="123", price="19.99", active="true")
print(item.id)      # 123 (int)
print(item.price)   # 19.99 (float)
print(item.active)  # True (bool)
```

---

## Field Validation

### Using Field()

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    # Required field with constraints
    name: str = Field(..., min_length=1, max_length=100)

    # Required with description (for docs)
    price: float = Field(..., gt=0, description="Price in USD")

    # Optional with default
    quantity: int = Field(default=1, ge=0)

    # With alias (JSON uses different name)
    product_id: str = Field(..., alias="productId")


# Field validation in action
product = Product(
    name="Widget",
    price=9.99,
    quantity=5,
    productId="ABC123"  # Note: using alias in input
)

print(product.product_id)  # "ABC123" (access by Python name)
```

### Common Field Constraints

| Constraint | Type | Description |
|------------|------|-------------|
| `...` (Ellipsis) | Any | Field is required |
| `default=X` | Any | Default value |
| `default_factory=fn` | Any | Default from function |
| `min_length=N` | str | Minimum string length |
| `max_length=N` | str | Maximum string length |
| `pattern=r"..."` | str | Regex pattern |
| `gt=N` | int/float | Greater than N |
| `ge=N` | int/float | Greater than or equal to N |
| `lt=N` | int/float | Less than N |
| `le=N` | int/float | Less than or equal to N |
| `multiple_of=N` | int/float | Must be multiple of N |

### String Validation

```python
from pydantic import BaseModel, Field

class Registration(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, pattern=r'^[a-zA-Z0-9_]+$')
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    password: str = Field(..., min_length=8)
```

### Numeric Validation

```python
from pydantic import BaseModel, Field

class Order(BaseModel):
    quantity: int = Field(..., ge=1, le=100)      # 1-100
    price: float = Field(..., gt=0)                # > 0
    discount: float = Field(0, ge=0, le=1)        # 0-1 (percentage)
    tip: float = Field(0, multiple_of=0.01)       # Cents precision
```

### Special String Types

```python
from pydantic import BaseModel, EmailStr, HttpUrl, IPvAnyAddress

class Contact(BaseModel):
    email: EmailStr                 # Validates email format
    website: HttpUrl               # Validates URL format
    ip_address: IPvAnyAddress      # Validates IP address

# Valid
contact = Contact(
    email="user@example.com",
    website="https://example.com",
    ip_address="192.168.1.1"
)

# Invalid - raises ValidationError
contact = Contact(
    email="not-an-email",          # Error!
    website="not-a-url",           # Error!
    ip_address="not-an-ip"         # Error!
)
```

---

## Custom Validators

### Field Validators

```python
from pydantic import BaseModel, field_validator

class User(BaseModel):
    name: str
    email: str
    age: int

    @field_validator('name')
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Name cannot be empty or whitespace')
        return v.strip()  # Can transform the value

    @field_validator('email')
    @classmethod
    def email_must_be_lowercase(cls, v: str) -> str:
        return v.lower()  # Always lowercase emails

    @field_validator('age')
    @classmethod
    def age_must_be_valid(cls, v: int) -> int:
        if v < 0 or v > 150:
            raise ValueError('Age must be between 0 and 150')
        return v


# Usage
user = User(name="  Alice  ", email="ALICE@Example.COM", age=30)
print(user.name)   # "Alice" (stripped)
print(user.email)  # "alice@example.com" (lowercased)
```

### Model Validators (Cross-Field)

```python
from pydantic import BaseModel, model_validator

class DateRange(BaseModel):
    start_date: str
    end_date: str

    @model_validator(mode='after')
    def check_dates(self) -> 'DateRange':
        if self.end_date < self.start_date:
            raise ValueError('end_date must be after start_date')
        return self


# Usage
valid = DateRange(start_date="2024-01-01", end_date="2024-12-31")  # OK
invalid = DateRange(start_date="2024-12-31", end_date="2024-01-01")  # Error!
```

### Validator Before Parsing

```python
from pydantic import BaseModel, field_validator

class Item(BaseModel):
    tags: list[str]

    @field_validator('tags', mode='before')
    @classmethod
    def split_tags(cls, v):
        """Accept comma-separated string or list."""
        if isinstance(v, str):
            return [tag.strip() for tag in v.split(',')]
        return v


# Both work:
item1 = Item(tags=["red", "blue", "green"])
item2 = Item(tags="red, blue, green")

print(item1.tags)  # ['red', 'blue', 'green']
print(item2.tags)  # ['red', 'blue', 'green']
```

---

## Nested Models

### Basic Nesting

```python
from pydantic import BaseModel
from typing import List

class Address(BaseModel):
    street: str
    city: str
    country: str
    postal_code: str

class Company(BaseModel):
    name: str
    address: Address  # Nested model

class User(BaseModel):
    name: str
    email: str
    address: Address
    employer: Company | None = None
    previous_addresses: List[Address] = []


# Usage
user = User(
    name="Alice",
    email="alice@example.com",
    address={
        "street": "123 Main St",
        "city": "NYC",
        "country": "USA",
        "postal_code": "10001"
    },
    employer={
        "name": "Acme Inc",
        "address": {
            "street": "456 Corp Ave",
            "city": "NYC",
            "country": "USA",
            "postal_code": "10002"
        }
    }
)

# Access nested data
print(user.address.city)           # "NYC"
print(user.employer.name)          # "Acme Inc"
print(user.employer.address.city)  # "NYC"
```

### Self-Referencing Models

```python
from pydantic import BaseModel
from typing import Optional, List

class TreeNode(BaseModel):
    value: str
    children: List['TreeNode'] = []  # Forward reference

# Rebuild the model to resolve forward references
TreeNode.model_rebuild()

# Usage
tree = TreeNode(
    value="root",
    children=[
        TreeNode(value="child1", children=[
            TreeNode(value="grandchild1"),
            TreeNode(value="grandchild2")
        ]),
        TreeNode(value="child2")
    ]
)
```

---

## Pydantic Settings

Pydantic Settings allows you to manage configuration from environment variables.

### Installation

```bash
pip install pydantic-settings
```

### Basic Settings

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Settings are read from environment variables.
    Variable names are case-insensitive.
    """
    database_url: str
    api_key: str
    debug: bool = False
    max_connections: int = 10

    class Config:
        env_file = ".env"  # Load from .env file


# .env file:
# DATABASE_URL=postgresql://localhost/mydb
# API_KEY=secret123
# DEBUG=true

# Usage
settings = Settings()
print(settings.database_url)  # "postgresql://localhost/mydb"
print(settings.debug)         # True (converted from "true")
```

### Environment Variable Prefixes

```python
from pydantic_settings import BaseSettings

class AppSettings(BaseSettings):
    debug: bool = False
    api_key: str

    class Config:
        env_prefix = "MYAPP_"  # Prefix for all vars

# Environment variables:
# MYAPP_DEBUG=true
# MYAPP_API_KEY=secret

settings = AppSettings()
```

### Nested Settings

```python
from pydantic_settings import BaseSettings
from pydantic import BaseModel

class DatabaseSettings(BaseModel):
    host: str = "localhost"
    port: int = 5432
    name: str = "app"
    user: str = "postgres"
    password: str

class Settings(BaseSettings):
    debug: bool = False
    database: DatabaseSettings

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"

# Environment variables:
# DEBUG=true
# DATABASE__HOST=localhost
# DATABASE__PORT=5432
# DATABASE__PASSWORD=secret
```

---

## Common Patterns

### Pattern 1: Request/Response Models

```python
from pydantic import BaseModel
from datetime import datetime

# What the client sends
class UserCreate(BaseModel):
    name: str
    email: str
    password: str

# What we store (internal)
class UserInDB(BaseModel):
    id: int
    name: str
    email: str
    hashed_password: str
    created_at: datetime

# What we return (no password!)
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True  # Allow creating from ORM objects
```

### Pattern 2: Partial Updates

```python
from pydantic import BaseModel
from typing import Optional

class UserUpdate(BaseModel):
    """All fields optional for partial updates."""
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None

def update_user(user_id: int, updates: UserUpdate):
    # Only update fields that were provided
    update_data = updates.model_dump(exclude_unset=True)
    # {'name': 'New Name'}  - only includes provided fields
```

### Pattern 3: Enums for Constrained Values

```python
from pydantic import BaseModel
from enum import Enum

class Status(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Task(BaseModel):
    title: str
    status: Status = Status.PENDING

# Valid
task = Task(title="Do stuff", status="active")
print(task.status)  # Status.ACTIVE

# Invalid
task = Task(title="Do stuff", status="invalid")  # ValidationError!
```

### Pattern 4: Computed Fields

```python
from pydantic import BaseModel, computed_field

class Rectangle(BaseModel):
    width: float
    height: float

    @computed_field
    @property
    def area(self) -> float:
        return self.width * self.height

rect = Rectangle(width=5, height=3)
print(rect.area)  # 15.0
print(rect.model_dump())  # {'width': 5.0, 'height': 3.0, 'area': 15.0}
```

### Pattern 5: Strict Mode

```python
from pydantic import BaseModel, ConfigDict

class StrictUser(BaseModel):
    """No type coercion - must be exact types."""
    model_config = ConfigDict(strict=True)

    id: int
    name: str

# This raises error in strict mode (string "123" not coerced)
user = StrictUser(id="123", name="Alice")  # ValidationError!

# Must use correct type
user = StrictUser(id=123, name="Alice")  # OK
```

---

## Practice Exercises

### Exercise 1: Product Model

Create a Product model with validation:
- `name`: Required, 1-100 characters
- `price`: Required, must be positive
- `quantity`: Optional, default 0, must be >= 0
- `sku`: Required, must match pattern "SKU-XXXX" (4 digits)

```python
# Your code here

# Expected:
# Product(name="Widget", price=9.99, sku="SKU-1234")  # OK
# Product(name="", price=9.99, sku="SKU-1234")       # Error: name too short
# Product(name="Widget", price=-5, sku="SKU-1234")  # Error: price must be positive
# Product(name="Widget", price=9.99, sku="ABC")     # Error: invalid SKU format
```

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    quantity: int = Field(default=0, ge=0)
    sku: str = Field(..., pattern=r'^SKU-\d{4}$')
```
</details>

### Exercise 2: User Registration with Validation

Create a registration model that:
- Validates email format
- Ensures password is at least 8 characters with 1 number
- Confirms password matches password_confirm

```python
# Your code here

# Expected:
# Registration(email="a@b.com", password="pass1234", password_confirm="pass1234")  # OK
# Registration(email="invalid", password="pass1234", password_confirm="pass1234")  # Error
# Registration(email="a@b.com", password="short", password_confirm="short")        # Error
# Registration(email="a@b.com", password="pass1234", password_confirm="different") # Error
```

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel, EmailStr, field_validator, model_validator

class Registration(BaseModel):
    email: EmailStr
    password: str
    password_confirm: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one number')
        return v

    @model_validator(mode='after')
    def check_passwords_match(self) -> 'Registration':
        if self.password != self.password_confirm:
            raise ValueError('Passwords do not match')
        return self
```
</details>

### Exercise 3: Settings with Defaults

Create an AppSettings class that reads from environment variables:
- `APP_DEBUG`: boolean, default False
- `APP_PORT`: integer, default 8000
- `APP_DATABASE_URL`: required string
- `APP_SECRET_KEY`: required string, at least 32 characters

```python
# Your code here
```

<details>
<summary>Solution</summary>

```python
from pydantic_settings import BaseSettings
from pydantic import Field

class AppSettings(BaseSettings):
    debug: bool = False
    port: int = 8000
    database_url: str
    secret_key: str = Field(..., min_length=32)

    class Config:
        env_prefix = "APP_"
        env_file = ".env"
```
</details>

---

## Next Steps

Now that you understand Pydantic, continue to:
- [Tutorial 5: ChromaDB Vector Database](./05-chromadb-vectors.md)
