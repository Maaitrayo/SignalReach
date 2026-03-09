# Coding Guidelines

Language: Python 3.12

Structure:
- src based architecture
- modular design
- avoid monolithic scripts

Rules:
- each module should contain one responsibility
- functions should be pure where possible
- use type hints everywhere
- use dataclasses or pydantic for structured data

Logging:
- use Python logging module

Error handling:
- never silently fail
- return clear error messages

File size:
- keep files under 300 lines