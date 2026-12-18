
# MiniRedis

A lightweight in-memory key-value database built using Python, TCP socket programming, and RESP-inspired communication.

## Features

- In-memory key-value storage
- Redis-inspired command interface
- RESP array request parsing and response encoding
- TCP client-server architecture
- Concurrent client connections
- Thread-safe storage operations
- Key expiration and TTL management
- JSON-based persistence
- Flask web dashboard
- Key creation, editing, deletion and expiration controls
- Interactive command console
- Automated unit tests

## Architecture

Browser Dashboard / TCP Client
          |
     Flask API / TCP Server
          |
    Command Processor
          |
      Storage Engine
          |
    In-memory Dictionary

## Technologies

- Python 3
- Flask
- TCP Socket Programming
- RESP-inspired protocol
- HTML, CSS, JavaScript
- JSON
- unittest

## Installation

Clone the repository:

    git clone https://github.com/Uzmaba/MiniRedis.git

Navigate into the project:

    cd MiniRedis

Install dependencies:

    py -m pip install -r requirements.txt

## Run the Web Dashboard

    py web.py

Open:

    http://127.0.0.1:5000

The web application also starts the TCP server on port 6380.

## Run the TCP Client

Open another terminal:

    py -m miniredis.client

## Run Tests

    py -m unittest discover -s tests -v

## Supported Commands

| Command | Description |
|---|---|
| PING | Test connection |
| SET | Store a key-value pair |
| GET | Retrieve a value |
| DEL | Delete keys |
| EXISTS | Check key existence |
| KEYS | List keys |
| EXPIRE | Set expiration |
| TTL | Check remaining lifetime |
| PERSIST | Remove expiration |
| SAVE | Save database |
| INFO | Database information |

## Project Purpose

MiniRedis demonstrates database fundamentals, network communication, concurrency, protocol design, data persistence, API development and software testing.

## Future Improvements

- Full Redis RESP compatibility
- Redis data structures such as Lists and Sets
- Improved persistence and recovery
- Performance benchmarking
- Memory usage monitoring
