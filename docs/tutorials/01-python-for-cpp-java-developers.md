# Tutorial 1: Python for C++/Java Developers

This tutorial helps developers with C++/Java experience transition to Python by highlighting key differences and modern Python idioms.

---

## Table of Contents

1. [Key Differences from C++/Java](#key-differences-from-cppjava)
2. [Type Hints (Modern Python)](#type-hints-modern-python)
3. [Classes in Python](#classes-in-python)
4. [Abstract Classes (Interfaces)](#abstract-classes-interfaces)
5. [Async/Await (Concurrency)](#asyncawait-concurrency)
6. [Common Gotchas](#common-gotchas)
7. [Practice Exercises](#practice-exercises)

---

## Key Differences from C++/Java

### No Compilation Step

Python is interpreted. You write `.py` files and run them directly:

```bash
python my_script.py
```

**C++/Java**:
```
source.cpp → compile → executable → run
source.java → compile → bytecode → JVM → run
```

**Python**:
```
source.py → interpreter → run
```

### Dynamic Typing

Variables don't have declared types. The type is determined at runtime:

```python
# Python - no type declaration needed
name = "Alice"      # str
age = 30            # int
height = 5.9        # float

# C++ equivalent would be:
# std::string name = "Alice";
# int age = 30;
# double height = 5.9;

# Java equivalent would be:
# String name = "Alice";
# int age = 30;
# double height = 5.9;
```

### Indentation Matters

Python uses indentation (not braces) to define blocks:

```python
# Python
def greet(name):
    if name:
        print(f"Hello, {name}")  # f-string = formatted string
    else:
        print("Hello, stranger")

# C++/Java equivalent uses { }
# void greet(string name) {
#     if (name != "") {
#         cout << "Hello, " << name << endl;
#     } else {
#         cout << "Hello, stranger" << endl;
#     }
# }
```

**Important**: Use 4 spaces for indentation (not tabs). Most editors can be configured to insert 4 spaces when you press Tab.

### No Semicolons

Line endings are implicit statement terminators:

```python
# Python - no semicolons
x = 5
y = 10
print(x + y)

# C++/Java - semicolons required
# int x = 5;
# int y = 10;
# cout << x + y << endl;
```

### No Main Function Required

Python scripts run top-to-bottom. But it's good practice to use the main guard:

```python
# script.py

def helper_function():
    return "I'm helping!"

def main():
    print("Main program")
    print(helper_function())

# This guard ensures main() only runs when script is executed directly
# Not when imported as a module
if __name__ == "__main__":
    main()
```

**Why the guard?**
- When you run `python script.py`, `__name__` equals `"__main__"`
- When you `import script`, `__name__` equals `"script"`
- This prevents code from running when the file is imported

---

## Type Hints (Modern Python)

Python 3.5+ supports optional type hints. This is the style we use in Resonance Graph:

```python
from typing import List, Optional, Dict, Any

def process_data(items: List[str], count: int = 10) -> Dict[str, int]:
    """
    Args:
        items: List of strings to process
        count: Maximum items (default 10)
    Returns:
        Dictionary mapping strings to counts
    """
    result: Dict[str, int] = {}
    for item in items[:count]:
        result[item] = len(item)
    return result
```

### Why Use Type Hints?

| Benefit | Explanation |
|---------|-------------|
| IDE Autocomplete | Your editor knows what methods are available |
| Static Analysis | Tools like mypy can catch type errors before runtime |
| Documentation | Types are part of the function signature |
| Pydantic Integration | Pydantic uses hints for validation (covered later) |

### Common Type Annotations

```python
from typing import List, Dict, Optional, Tuple, Union, Any, Callable

# Basic types
name: str = "Alice"
age: int = 30
price: float = 19.99
is_active: bool = True

# Collections
names: List[str] = ["Alice", "Bob", "Charlie"]
scores: Dict[str, int] = {"Alice": 95, "Bob": 87}
coordinates: Tuple[float, float] = (40.7128, -74.0060)

# Optional (can be None)
middle_name: Optional[str] = None  # str or None

# Union (multiple possible types)
id_value: Union[int, str] = "abc123"  # can be int or str

# Any (avoid when possible)
data: Any = {"anything": "goes"}

# Functions as types
callback: Callable[[int, int], int]  # takes 2 ints, returns int
```

### Python 3.10+ Simplified Syntax

```python
# Python 3.9 and earlier
from typing import List, Optional, Union

def process(items: List[str]) -> Optional[str]:
    pass

value: Union[int, str] = 42

# Python 3.10+
def process(items: list[str]) -> str | None:
    pass

value: int | str = 42
```

---

## Classes in Python

Python classes are much less verbose than Java:

```python
class User:
    """A simple user class."""

    # Class variable (shared by all instances)
    user_count: int = 0

    def __init__(self, name: str, age: int):
        """Constructor - like __init__ in C++ or constructor in Java."""
        # Instance variables
        self.name = name
        self.age = age

        # Increment class variable
        User.user_count += 1

    def greet(self) -> str:
        """Instance method - 'self' is like 'this' in C++/Java."""
        return f"Hi, I'm {self.name}"

    def __str__(self) -> str:
        """Called when converting to string (like toString() in Java)."""
        return f"User(name={self.name}, age={self.age})"

    def __repr__(self) -> str:
        """Called when debugging (like toString() but more detailed)."""
        return f"User(name='{self.name}', age={self.age})"

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Class method - like static factory in Java.
        'cls' refers to the class itself."""
        return cls(data["name"], data["age"])

    @staticmethod
    def validate_age(age: int) -> bool:
        """Static method - no access to instance or class."""
        return 0 < age < 150


# Usage
user = User("Alice", 30)
print(user.greet())       # "Hi, I'm Alice"
print(str(user))          # "User(name=Alice, age=30)"

# From dictionary
data = {"name": "Bob", "age": 25}
user2 = User.from_dict(data)

# Static method
print(User.validate_age(30))  # True
print(User.validate_age(-5))  # False

# Class variable
print(User.user_count)  # 2
```

### Comparison: Java vs Python Class

**Java:**
```java
public class User {
    private String name;
    private int age;

    public User(String name, int age) {
        this.name = name;
        this.age = age;
    }

    public String getName() {
        return this.name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String greet() {
        return "Hi, I'm " + this.name;
    }

    @Override
    public String toString() {
        return "User(name=" + name + ", age=" + age + ")";
    }
}
```

**Python:**
```python
class User:
    def __init__(self, name: str, age: int):
        self.name = name  # No getters/setters needed by default
        self.age = age

    def greet(self) -> str:
        return f"Hi, I'm {self.name}"

    def __str__(self) -> str:
        return f"User(name={self.name}, age={self.age})"
```

### Properties (Getters/Setters When Needed)

```python
class Temperature:
    def __init__(self, celsius: float):
        self._celsius = celsius  # "Private" by convention (underscore)

    @property
    def celsius(self) -> float:
        """Getter for celsius."""
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        """Setter with validation."""
        if value < -273.15:
            raise ValueError("Temperature below absolute zero!")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        """Computed property."""
        return (self._celsius * 9/5) + 32


# Usage - looks like attribute access, but calls methods
temp = Temperature(25)
print(temp.celsius)     # 25 (calls getter)
print(temp.fahrenheit)  # 77.0 (computed)
temp.celsius = 30       # Calls setter with validation
```

---

## Abstract Classes (Interfaces)

Python's equivalent to Java interfaces or C++ abstract classes:

```python
from abc import ABC, abstractmethod

class DatabaseInterface(ABC):
    """Abstract base class - cannot be instantiated."""

    @abstractmethod
    def connect(self) -> None:
        """Must be implemented by subclasses."""
        pass

    @abstractmethod
    def query(self, sql: str) -> list:
        """Must be implemented by subclasses."""
        pass

    def close(self) -> None:
        """Optional: concrete method with default implementation."""
        print("Closing connection...")


class PostgresDatabase(DatabaseInterface):
    """Concrete implementation."""

    def connect(self) -> None:
        print("Connecting to Postgres...")

    def query(self, sql: str) -> list:
        return ["result1", "result2"]


class MySQLDatabase(DatabaseInterface):
    """Another concrete implementation."""

    def connect(self) -> None:
        print("Connecting to MySQL...")

    def query(self, sql: str) -> list:
        return ["mysql_result"]


# Usage
db: DatabaseInterface = PostgresDatabase()  # Type hint with abstract class
db.connect()
results = db.query("SELECT * FROM users")

# This would raise TypeError:
# db2 = DatabaseInterface()  # Can't instantiate abstract class
```

### Comparison: Java Interface vs Python ABC

**Java:**
```java
public interface Database {
    void connect();
    List<String> query(String sql);
}

public class PostgresDatabase implements Database {
    @Override
    public void connect() {
        System.out.println("Connecting...");
    }

    @Override
    public List<String> query(String sql) {
        return Arrays.asList("result");
    }
}
```

**Python:**
```python
from abc import ABC, abstractmethod

class Database(ABC):
    @abstractmethod
    def connect(self) -> None:
        pass

    @abstractmethod
    def query(self, sql: str) -> list:
        pass

class PostgresDatabase(Database):
    def connect(self) -> None:
        print("Connecting...")

    def query(self, sql: str) -> list:
        return ["result"]
```

---

## Async/Await (Concurrency)

### The Problem

Web servers handle many requests. Waiting for I/O (database, API calls) blocks the thread.

**C++/Java Approach**: Use threads or thread pools

**Python Approach**: Use async/await (cooperative multitasking in a single thread)

### Synchronous (Blocking) Code - BAD for Web Servers

```python
import requests  # Synchronous HTTP library

def fetch_data_sync():
    # This BLOCKS the entire thread while waiting for response
    response = requests.get("http://api.example.com")
    return response.json()

# If 100 users call this simultaneously, you need 100 threads
# Each thread waits, doing nothing, wasting resources
```

### Asynchronous (Non-Blocking) Code - GOOD for Web Servers

```python
import asyncio
import httpx  # Async HTTP library

async def fetch_data_async():
    # This YIELDS control while waiting for response
    async with httpx.AsyncClient() as client:
        response = await client.get("http://api.example.com")
        return response.json()

# If 100 users call this simultaneously, they all share ONE thread
# While one request waits, another can run
```

### How Async/Await Works

```python
import asyncio

async def slow_operation(name: str, seconds: int) -> str:
    print(f"{name}: Starting...")
    await asyncio.sleep(seconds)  # Simulates I/O wait
    print(f"{name}: Done!")
    return f"{name} completed"

async def main():
    # Sequential execution (slow - 3 seconds total)
    result1 = await slow_operation("Task1", 1)
    result2 = await slow_operation("Task2", 2)

    # Concurrent execution (fast - 2 seconds total)
    result1, result2 = await asyncio.gather(
        slow_operation("Task1", 1),
        slow_operation("Task2", 2)
    )

# Run the async code
asyncio.run(main())
```

### Mental Model

```
Synchronous:
    Thread 1: [Request 1 ─────wait─────] [Request 2 ─────wait─────]
              |_________5 seconds______|_|_________5 seconds______|
              Total: 10 seconds

Asynchronous:
    Thread 1: [Request 1─┐          ┌──done]
                         │  yield   │
              [Request 2─┘──────────┴──done]
              |__________5 seconds_________|
              Total: 5 seconds
```

### Key Concepts

| Concept | Explanation |
|---------|-------------|
| `async def` | Declares a coroutine (pausable function) |
| `await` | Pauses execution until result is ready; other coroutines can run |
| `asyncio.run()` | Starts the event loop and runs a coroutine |
| `asyncio.gather()` | Runs multiple coroutines concurrently |
| `asyncio.sleep()` | Async version of `time.sleep()` |

### When to Use Async

| Use Case | Use Async? | Why |
|----------|------------|-----|
| HTTP requests | Yes | Network I/O |
| Database queries | Yes | Network/Disk I/O |
| File reading | Maybe | Disk I/O |
| CPU-heavy computation | No | Doesn't yield; use threading/multiprocessing |
| Simple scripts | No | Adds complexity without benefit |
| Web API endpoints | Yes | Handle many concurrent requests |

---

## Common Gotchas

### Gotcha 1: Mutable Default Arguments

```python
# WRONG - list is shared between all calls!
def add_item(item, items=[]):
    items.append(item)
    return items

print(add_item("a"))  # ['a']
print(add_item("b"))  # ['a', 'b']  <- WAT?!

# RIGHT - use None as default
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

### Gotcha 2: Late Binding in Closures

```python
# WRONG - all functions return 4!
functions = []
for i in range(5):
    functions.append(lambda: i)

print(functions[0]())  # 4 (not 0!)
print(functions[1]())  # 4 (not 1!)

# RIGHT - capture the value
functions = []
for i in range(5):
    functions.append(lambda i=i: i)  # i=i captures current value

print(functions[0]())  # 0
print(functions[1]())  # 1
```

### Gotcha 3: String Interning

```python
# Strings that look like identifiers are interned
a = "hello"
b = "hello"
print(a is b)  # True (same object)

# But strings with spaces are not
a = "hello world"
b = "hello world"
print(a is b)  # False (different objects)
print(a == b)  # True (same value)

# RULE: Always use == for value comparison
#       Only use 'is' for None checks
```

### Gotcha 4: Integer Division

```python
# Python 3 behavior
print(5 / 2)   # 2.5 (float division)
print(5 // 2)  # 2   (integer division)

# This is different from C++/Java where 5/2 = 2
```

### Gotcha 5: Modifying Lists While Iterating

```python
# WRONG - skips elements!
numbers = [1, 2, 3, 4, 5]
for num in numbers:
    if num % 2 == 0:
        numbers.remove(num)
print(numbers)  # [1, 3, 5] - looks right but...

numbers = [1, 2, 4, 6, 8]
for num in numbers:
    if num % 2 == 0:
        numbers.remove(num)
print(numbers)  # [1, 4, 8] - wrong! Skipped 6

# RIGHT - create new list
numbers = [1, 2, 4, 6, 8]
numbers = [num for num in numbers if num % 2 != 0]
print(numbers)  # [1]

# Or iterate over a copy
for num in numbers.copy():
    if num % 2 == 0:
        numbers.remove(num)
```

---

## Practice Exercises

### Exercise 1: Basic Class

Create a `Rectangle` class with `width` and `height` properties, an `area()` method, and a `__str__` method.

```python
# Your code here

# Expected usage:
# rect = Rectangle(5, 3)
# print(rect.area())  # 15
# print(rect)         # Rectangle(5x3)
```

<details>
<summary>Solution</summary>

```python
class Rectangle:
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def __str__(self) -> str:
        return f"Rectangle({self.width}x{self.height})"
```
</details>

### Exercise 2: Abstract Class

Create an abstract `Shape` class with an abstract `area()` method. Implement `Circle` and `Square` subclasses.

```python
# Your code here

# Expected usage:
# shapes: List[Shape] = [Circle(5), Square(4)]
# for shape in shapes:
#     print(shape.area())
```

<details>
<summary>Solution</summary>

```python
from abc import ABC, abstractmethod
import math

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        pass

class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

class Square(Shape):
    def __init__(self, side: float):
        self.side = side

    def area(self) -> float:
        return self.side ** 2
```
</details>

### Exercise 3: Async Function

Write an async function that fetches data from two URLs concurrently and returns both results.

```python
# Your code here

# Expected usage:
# results = await fetch_both(
#     "http://api.example.com/users",
#     "http://api.example.com/posts"
# )
```

<details>
<summary>Solution</summary>

```python
import asyncio
import httpx

async def fetch_both(url1: str, url2: str) -> tuple:
    async with httpx.AsyncClient() as client:
        result1, result2 = await asyncio.gather(
            client.get(url1),
            client.get(url2)
        )
        return result1.json(), result2.json()
```
</details>

---

## Next Steps

Now that you understand Python basics, continue to:
- [Tutorial 2: FastAPI - Modern Python Web Framework](./02-fastapi-web-framework.md)
