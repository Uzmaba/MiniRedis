
# MiniRedis 2.0

A Python-based, Redis-inspired in-memory key-value database featuring a custom command processor, TCP client-server communication, data persistence, and a web-based monitoring dashboard.

## Overview

MiniRedis is a lightweight database system designed to demonstrate fundamental backend and database engineering concepts.

It provides an in-memory storage engine that allows users to store, retrieve, modify, and delete key-value pairs through a command-line client or a web dashboard.

## Features

## Features

- **In-Memory Key-Value Storage:** Stores data as key-value pairs for fast access.
- **Thread Safety:** Uses Python threading locks to protect shared data.
- **Key Expiration (TTL):** Supports automatic expiration of keys.
- **Redis-Inspired Commands:** Supports commands such as SET, GET, DEL, EXISTS, KEYS, INCR, DECR, APPEND, and more.
- **TCP Client-Server Communication:** Allows clients to communicate with the server over a TCP connection.
- **Web Dashboard:** Provides a browser-based interface to manage stored keys and execute commands.
- **Data Persistence:** Saves stored data to a JSON file and restores it when the application restarts.
- **Command History:** Keeps track of commands executed through the dashboard.
- **Database Management:** Supports operations such as DBSIZE, FLUSHDB, RANDOMKEY, and RENAME.
- **Information and Statistics:** Provides server information through the INFO command and dashboard statistics.
- **Automated Testing:** Includes tests for storage, commands, protocol, web routes, and concurrency.

## Application Screenshots

### Dashboard Overview
![MiniRedis Dashboard](screenshots/dashboard.png)

### Key Manager
![MiniRedis Key Manager](screenshots/key-manager.png)

### Command Console
![MiniRedis Command Console](screenshots/command-console.png)

### Database Engine
- In-memory key-value storage
- Thread-safe operations using RLock
- Multiple key operations
- Atomic numeric operations
- Key renaming
- Key expiration and TTL management
- Random key retrieval

### Supported Commands

| Command | Description |
|---|---|
| PING | Check server response |
| SET | Store a key-value pair |
| GET | Retrieve a value |
| DEL | Delete keys |
| EXISTS | Check key existence |
| KEYS | List all keys |
| INCR | Increment a value |
| DECR | Decrement a value |
| INCRBY | Increment by an amount |
| DECRBY | Decrement by an amount |
| APPEND | Append text |
| MGET | Retrieve multiple values |
| MSET | Set multiple key-value pairs |
| MSETNX | Set multiple keys if none exist |
| EXPIRE | Set expiration |
| TTL | Check remaining lifetime |
| PERSIST | Remove expiration |
| TYPE | Identify value type |
| RENAME | Rename a key |
| DBSIZE | Count stored keys |
| RANDOMKEY | Retrieve a random key |
| FLUSHDB | Clear the database |
| SAVE | Save database snapshot |
| INFO | Display database information |

### Networking
- TCP client-server architecture
- Concurrent client handling
- Custom RESP-inspired response encoding
- Socket communication

### Persistence
- JSON-based snapshots
- Database recovery on startup
- Temporary-file replacement during saving

### Web Dashboard
- Database statistics
- Key management
- Search functionality
- Command execution console
- TTL management
- Command history
- Database save operation

## Technology Stack

- Python
- Flask
- Socket Programming
- Threading
- JSON
- HTML
- CSS
- JavaScript

## Project Structure

```text
MiniRedis/
├── main.py
├── web.py
├── requirements.txt
├── README.md
├── miniredis/
│   ├── __init__.py
│   ├── runtime.py
│   ├── storage.py
│   ├── commands.py
│   ├── protocol.py
│   ├── server.py
│   └── client.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── tests/
└── screenshots/
```


## Installation

Clone the repository:

```bash
git clone https://github.com/Uzmaba/MiniRedis.git
cd MiniRedis
```

Install dependencies:

```bash
py -m pip install -r requirements.txt
```

## Running MiniRedis

Start the complete application:

```bash
py main.py
```

This starts both services in one process.

- Web dashboard: http://127.0.0.1:5000
- TCP server: 127.0.0.1:6380

Keep this terminal running.

## Using the TCP Client

Open another terminal in the project directory:

```bash
py -m miniredis.client
```

Example commands:

```text
PING
SET name MiniRedis
GET name
INCR counter
TTL name
KEYS
INFO
```

Enter `EXIT` or `QUIT` to close the client.

## Running Tests

After the complete implementation is ready:

```bash
py -m pytest -v
```

## Important

Use `py main.py` to run the dashboard and TCP server together. Running
`py web.py` and `py -m miniredis.server` as separate processes creates
separate in-memory databases.


## Example Commands

```text
PING
SET name Uzma
GET name
INCR visits
INCRBY visits 5
APPEND name Khan
MSET city Solapur country India
MGET name city country
EXPIRE name 60
TTL name
INFO
SAVE
```

## Data Persistence

MiniRedis stores database snapshots in:

```text
miniredis_data.json
```

The snapshot contains stored values and their expiration timestamps.

## Learning Objectives

This project demonstrates:

- Data structures and in-memory storage
- Thread synchronization
- Command parsing and execution
- TCP socket programming
- Client-server architecture
- Serialization and deserialization
- Data persistence and recovery
- REST API development
- Frontend-backend integration

## Limitations

MiniRedis is an educational Redis-inspired database, not a production replacement for Redis.

It uses a custom command transport and a simplified RESP-inspired response format. It does not implement the complete Redis protocol.

## Author

Developed as a Python backend and database systems project.
