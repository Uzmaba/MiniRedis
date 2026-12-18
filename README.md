
# MiniRedis

A lightweight in-memory key-value database built from scratch using Python.

## Features

- Key-value data storage
- Redis-inspired command interface
- TCP client-server architecture
- Concurrent client connections
- Key expiration using TTL
- JSON-based data persistence
- Thread-safe storage operations
- Automated unit tests

## Architecture

Client → TCP Server → Command Processor → Storage Engine

## Supported Commands

| Command | Description |
|---|---|
| PING | Test server connection |
| SET | Store a key-value pair |
| GET | Retrieve a value |
| DEL | Delete keys |
| EXISTS | Check key existence |
| KEYS | List stored keys |
| EXPIRE | Set expiration |
| TTL | Check remaining lifetime |
| PERSIST | Remove expiration |
| SAVE | Save database |
| INFO | Display database information |

## Technologies

- Python
- TCP Socket Programming
- Threading
- JSON
- Unit Testing

## Run Locally

Clone the repository:

    git clone YOUR_REPOSITORY_URL

Navigate into the project:

    cd MiniRedis

Start the server:

    python main.py

Open another terminal and start the client:

    python -m miniredis.client

## Run Tests

    python -m unittest discover -s tests -v

## Project Purpose

MiniRedis demonstrates fundamental database engineering concepts,
networking, concurrency, data persistence and command processing.

## Future Improvements

- Redis Serialization Protocol (RESP)
- List and Set data structures
- Improved persistence and recovery
- Benchmarking against Redis
- Memory usage monitoring
