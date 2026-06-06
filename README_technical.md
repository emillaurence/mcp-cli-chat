# MCP Chat - Technical Documentation

This technical documentation provides comprehensive details about the MCP Chat architecture, API reference, advanced usage patterns, performance considerations, and deployment strategies.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Architecture](#system-architecture)
3. [API Documentation](#api-documentation)
4. [Advanced Usage Examples](#advanced-usage-examples)
5. [Performance Considerations](#performance-considerations)
6. [Troubleshooting Guide](#troubleshooting-guide)
7. [Contributing Guidelines](#contributing-guidelines)
8. [Security Considerations](#security-considerations)
9. [Deployment Guidelines](#deployment-guidelines)
10. [Appendix](#appendix)

---

## Architecture Overview

### Core Design Principles

The MCP Chat application is built on several fundamental design principles:

1. **Async-First Architecture**: All I/O operations use Python's asyncio for non-blocking execution
2. **Protocol-Oriented Design**: MCP (Model Context Protocol) defines the interface for extensibility
3. **Separation of Concerns**: CLI logic, chat logic, and MCP communication are cleanly separated
4. **Dependency Injection**: Services are injected through constructors for testability
5. **Context Manager Pattern**: Resources are managed using async context managers for proper cleanup

### Technology Stack

- **Python**: 3.10+
- **Anthropic API**: Claude AI model integration
- **MCP Protocol**: Model Context Protocol v1.8.0+
- **prompt-toolkit**: Terminal interface library
- **uv**: Fast Python package manager (recommended)
- **AsyncIO**: Python's asynchronous I/O framework

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         CLI Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Auto-complete│  │ Key Bindings │  │    History   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                    Chat Logic Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Command Parse│  │ Document Ref │  │ Message Mgmt │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   Core Services Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Claude API │  │ Tool Manager │  │  Chat Core   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                    MCP Protocol Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ MCP Client   │  │ MCP Server   │  │ Tool/Resource │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Input → CLI Parser → Command/Resource Handler → Tool Manager
                                                         │
                                                         ▼
                                              MCP Client ← MCP Server
                                                         │
                                                         ▼
                                              Claude API → Response
                                                         │
                                                         ▼
                                              Response Formatter → Display
```

### Data Flow Architecture

1. **Input Processing**: User input is parsed for commands (`/`) or resources (`@`)
2. **Context Building**: Documents and tools are loaded based on references
3. **Message Construction**: Messages are formatted for Claude API
4. **Tool Execution**: Claude's tool requests are executed via MCP clients
5. **Response Handling**: Responses are parsed and formatted for display
6. **State Management**: Conversation history and context are maintained

### Async Architecture Patterns

The application uses several async patterns:

- **Async Context Managers**: For resource cleanup
- **Async Generators**: For streaming data (future enhancement)
- **Async Iteration**: For processing multiple tool results
- **Concurrent Execution**: For parallel tool execution (future enhancement)

---

## System Architecture

### Application Initialization Flow

```python
async def main():
    # 1. Load environment variables
    load_dotenv()

    # 2. Validate configuration
    claude_model = os.getenv("CLAUDE_MODEL")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

    # 3. Initialize Claude service
    claude_service = Claude(model=claude_model)

    # 4. Set up MCP clients
    async with AsyncExitStack() as stack:
        # Primary document server
        doc_client = await stack.enter_async_context(
            MCPClient(command=command, args=args)
        )

        # Additional custom servers
        for server_script in server_scripts:
            client = await stack.enter_async_context(
                MCPClient(command="uv", args=["run", server_script])
            )

        # 5. Initialize chat and CLI
        chat = CliChat(doc_client, clients, claude_service)
        cli = CliApp(chat)

        # 6. Run application
        await cli.initialize()
        await cli.run()
```

### Message Processing Flow

```
1. User Input received
   ↓
2. Parse for @document or /command syntax
   ↓
3. If @document: Load document content via MCP resource
   ↓
4. If /command: Execute prompt template via MCP
   ↓
5. Build message with context
   ↓
6. Send to Claude API with available tools
   ↓
7. Process response:
   - If text response: Display and continue
   - If tool_use: Execute tool, send result back
   ↓
8. Repeat until stop_reason != "tool_use"
   ↓
9. Display final response
```

### Event Loop Configuration

```python
# Windows compatibility
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Run async main
asyncio.run(main())
```

### Context Manager Patterns

All MCP clients use async context managers for proper resource cleanup:

```python
async with MCPClient(command="python", args=["server.py"]) as client:
    # Use client
    tools = await client.list_tools()
# Automatic cleanup on exit
```

---

## API Documentation

### Claude Service (`core.claude.Claude`)

Anthropic Claude API wrapper with message management.

#### Constructor

```python
def __init__(self, model: str)
```

**Parameters:**
- `model`: Claude model identifier (e.g., "claude-sonnet-4-5")

#### Methods

##### `add_user_message`

```python
def add_user_message(self, messages: list, message)
```

Adds a user message to the message history.

**Parameters:**
- `messages`: List of message dictionaries
- `message`: Message content (string or Message object)

##### `add_assistant_message`

```python
def add_assistant_message(self, messages: list, message)
```

Adds an assistant message to the message history.

**Parameters:**
- `messages`: List of message dictionaries
- `message`: Message content (string or Message object)

##### `text_from_message`

```python
def text_from_message(self, message: Message) -> str
```

Extracts text content from a Claude Message object.

**Parameters:**
- `message`: Anthropic Message object

**Returns:** String containing all text blocks

##### `chat`

```python
def chat(
    self,
    messages,
    system=None,
    temperature=1.0,
    stop_sequences=[],
    tools=None,
    thinking=False,
    thinking_budget=1024,
) -> Message
```

Sends messages to Claude API and returns response.

**Parameters:**
- `messages`: List of message dictionaries
- `system`: Optional system prompt
- `temperature`: Sampling temperature (0.0-1.0)
- `stop_sequences`: Sequences that stop generation
- `tools`: List of available tools for Claude
- `thinking`: Enable thinking mode
- `thinking_budget`: Tokens for thinking

**Returns:** Anthropic Message object

**Example:**
```python
claude = Claude(model="claude-sonnet-4-5")
response = claude.chat(
    messages=[{"role": "user", "content": "Hello"}],
    temperature=0.7,
    tools=tool_definitions
)
```

### MCP Client (`mcp_client.MCPClient`)

MCP protocol client for server communication.

#### Constructor

```python
def __init__(self, command: str, args: list, env: dict = None)
```

**Parameters:**
- `command`: Command to spawn MCP server (e.g., "python", "uv")
- `args`: Arguments for the command
- `env`: Optional environment variables

#### Async Context Manager

```python
async def __aenter__(self)
async def __aexit__(self, exc_type, exc_val, exc_tb)
```

Manages MCP server lifecycle.

#### Methods

##### `session`

```python
def session(self) -> ClientSession
```

Returns active MCP client session.

##### `list_tools`

```python
async def list_tools(self)
```

Lists available tools from MCP server.

**Returns:** List of tool definitions

##### `list_prompts`

```python
async def list_prompts(self)
```

Lists available prompts from MCP server.

**Returns:** List of prompt definitions

##### `read_resource`

```python
async def read_resource(self, uri: str)
```

Reads a resource by URI.

**Parameters:**
- `uri`: Resource URI (e.g., "docs://documents/deposition.md")

**Returns:** Resource content

##### `get_prompt`

```python
async def get_prompt(self, name: str, arguments: dict)
```

Gets a prompt template by name.

**Parameters:**
- `name`: Prompt name
- `arguments`: Prompt arguments

**Returns:** Formatted prompt messages

**Example:**
```python
async with MCPClient(command="python", args=["mcp_server.py"]) as client:
    tools = await client.list_tools()
    prompts = await client.list_prompts()
    doc_content = await client.read_resource("docs://documents/test.md")
```

### Tool Manager (`core.tools.ToolManager`)

Manages tool discovery and execution across MCP clients.

#### Class Methods

##### `get_all_tools`

```python
@classmethod
async def get_all_tools(cls, clients: dict) -> list
```

Aggregates tools from all MCP clients.

**Parameters:**
- `clients`: Dictionary of MCP clients

**Returns:** List of all available tools

##### `execute_tool_requests`

```python
@classmethod
async def execute_tool_requests(cls, clients: dict, response: Message) -> list
```

Executes tool requests from Claude response.

**Parameters:**
- `clients`: Dictionary of MCP clients
- `response`: Claude response with tool_use blocks

**Returns:** List of tool results formatted as messages

### Chat Core (`core.chat.Chat`)

Core chat orchestration and message management.

#### Constructor

```python
def __init__(self, claude_service: Claude, clients: dict[str, MCPClient])
```

**Parameters:**
- `claude_service`: Claude service instance
- `clients`: Dictionary of MCP clients

#### Methods

##### `_process_query`

```python
async def _process_query(self, query: str)
```

Processes user query and adds to message history.

**Parameters:**
- `query`: User query string

##### `run`

```python
async def run(self, query: str) -> str
```

Executes chat interaction with tool handling.

**Parameters:**
- `query`: User query string

**Returns:** Final text response

**Algorithm:**
```
1. Add user query to message history
2. Loop:
   a. Send messages to Claude with available tools
   b. Add Claude response to history
   c. If stop_reason == "tool_use":
      - Execute tools via ToolManager
      - Add tool results to history
      - Continue loop
   d. Else:
      - Extract and return text response
      - Break loop
```

### CLI Chat (`core.cli_chat.CliChat`)

Bridges CLI interface with chat logic.

#### Constructor

```python
def __init__(self, doc_client: MCPClient, clients: dict, claude_service: Claude)
```

**Parameters:**
- `doc_client`: Primary MCP client for documents
- `clients`: Dictionary of all MCP clients
- `claude_service`: Claude service instance

#### Methods

##### `run` (inherited from `Chat`)

```python
async def run(self, query: str) -> str
```

Executes a chat interaction. Internally calls `_process_query()` (overridden
in `CliChat` to handle `/command` and `@document` syntax) then loops through
Claude API calls and tool executions until a final text response is produced.

**Parameters:**
- `query`: User query string

**Returns:** Final text response

##### `list_docs_ids`

```python
async def list_docs_ids(self) -> list
```

Lists available document IDs.

**Returns:** List of document resource IDs

##### `list_prompts`

```python
async def list_prompts(self) -> list
```

Lists available prompts.

**Returns:** List of prompt definitions

### CLI Application (`core.cli.CliApp`)

Terminal interface with auto-completion and key bindings.

#### Constructor

```python
def __init__(self, agent: CliChat)
```

**Parameters:**
- `agent`: CliChat instance

#### Methods

##### `initialize`

```python
async def initialize(self)
```

Initializes CLI resources and prompts.

##### `refresh_resources`

```python
async def refresh_resources(self)
```

Refreshes available resources from MCP server.

##### `refresh_prompts`

```python
async def refresh_prompts(self)
```

Refreshes available prompts from MCP server.

##### `run`

```python
async def run(self)
```

Main CLI event loop.

**Behavior:**
- Displays prompt `>`
- Accepts user input
- Processes input via agent.run()
- Displays response
- Handles KeyboardInterrupt for exit

### MCP Server (`mcp_server.py`)

Document MCP server with tool, resource, and prompt definitions.

#### Components

##### Document Storage

```python
docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    # Values are content strings, not file paths
}
```

##### Tools

- **read_doc_contents**: Reads a document's content by ID
- **edit_document**: Replaces a string in a document's content

##### Resources

- **docs://documents**: Lists all document IDs (JSON)
- **docs://documents/{doc_id}**: Fetches a document's content by ID

##### Prompts

- **format**: Rewrites a document's contents in Markdown format

**Extending the Server:**

```python
# Add new document (value is the content string)
docs["new_doc.md"] = "Content of the new document"

# Add new tool
@mcp.tool(name="search_docs", description="Search documents")
def search_documents(keyword: str):
    results = {k: v for k, v in docs.items() if keyword.lower() in v.lower()}
    return results

# Add new prompt
@mcp.prompt(name="analyze", description="Analyze document")
def analyze_document(doc_id: str):
    return [base.UserMessage(f"Analyze {doc_id}")]
```

---

## Advanced Usage Examples

### 1. Custom MCP Server Integration

Create a custom MCP server for file system operations:

```python
# filesystem_server.py
from mcp.server.fastmcp import FastMCP
from pydantic import Field
import os

mcp = FastMCP("FileSystem", log_level="ERROR")

@mcp.tool(name="read_file", description="Read file contents")
def read_file(path: str = Field(description="File path")):
    with open(path, 'r') as f:
        return f.read()

@mcp.tool(name="write_file", description="Write content to file")
def write_file(path: str, content: str):
    with open(path, 'w') as f:
        f.write(content)
    return "File written successfully"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

Run with custom server:

```bash
uv run main.py filesystem_server.py
```

### 2. Custom Document Storage Backend

Implement SQLite-based document storage:

```python
# sqlite_storage.py
import sqlite3
from contextlib import contextmanager

class DocumentStorage:
    def __init__(self, db_path="documents.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    def add_document(self, doc_id: str, content: str):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO documents (id, content) VALUES (?, ?)",
                (doc_id, content)
            )
            conn.commit()

    def get_document(self, doc_id: str) -> str:
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT content FROM documents WHERE id = ?",
                (doc_id,)
            )
            result = cursor.fetchone()
            return result[0] if result else None

    def list_documents(self) -> list:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT id FROM documents")
            return [row[0] for row in cursor.fetchall()]
```

### 3. Multi-Model Configuration

Configure multiple Claude models with runtime switching:

```python
# model_config.py
from core.claude import Claude

class ModelManager:
    MODELS = {
        "fast": "claude-haiku-4",
        "balanced": "claude-sonnet-4-5",
        "powerful": "claude-opus-4"
    }

    def __init__(self, default="balanced"):
        self.current_model = self.MODELS[default]
        self.claude = Claude(model=self.current_model)

    def switch_model(self, model_name: str):
        if model_name in self.MODELS:
            self.current_model = self.MODELS[model_name]
            self.claude = Claude(model=self.current_model)

    def get_current_model(self) -> str:
        return self.current_model
```

### 4. Conversation Persistence

Implement save/load functionality for conversations:

```python
# persistence.py
import json
from datetime import datetime
from pathlib import Path

class ConversationPersistence:
    def __init__(self, storage_dir="conversations"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)

    def save_conversation(self, messages: list, session_id: str = None):
        if session_id is None:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        filepath = self.storage_dir / f"{session_id}.json"

        with open(filepath, 'w') as f:
            json.dump({
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "messages": messages
            }, f, indent=2)

        return session_id

    def load_conversation(self, session_id: str) -> list:
        filepath = self.storage_dir / f"{session_id}.json"

        if not filepath.exists():
            raise FileNotFoundError(f"Conversation {session_id} not found")

        with open(filepath, 'r') as f:
            data = json.load(f)

        return data["messages"]

    def list_conversations(self) -> list:
        conversations = []
        for filepath in self.storage_dir.glob("*.json"):
            with open(filepath, 'r') as f:
                data = json.load(f)
                conversations.append({
                    "session_id": data["session_id"],
                    "timestamp": data["timestamp"],
                    "message_count": len(data["messages"])
                })
        return sorted(conversations, key=lambda x: x["timestamp"], reverse=True)
```

### 5. Streaming Responses

Implement streaming for long responses:

```python
# streaming_chat.py
from core.claude import Claude
from core.tools import ToolManager

class StreamingChat:
    def __init__(self, claude_service: Claude, clients: dict):
        self.claude_service = claude_service
        self.clients = clients
        self.messages = []

    async def run_streaming(self, query: str):
        self.messages.append({"role": "user", "content": query})

        while True:
            # Enable streaming in Claude API
            with self.claude_service.client.messages.stream(
                model=self.claude_service.model,
                max_tokens=8000,
                messages=self.messages,
                tools=await ToolManager.get_all_tools(self.clients)
            ) as stream:
                for text in stream.text_stream:
                    yield text  # Stream text chunks

            # Handle tool use similarly
            # ...

            break
```

### 6. Custom Tool Execution Hooks

Add logging and metrics to tool execution:

```python
# tool_hooks.py
import time
from functools import wraps
from typing import Callable
import logging

logger = logging.getLogger(__name__)

class ToolMetrics:
    def __init__(self):
        self.execution_times = {}
        self.call_counts = {}

    def record_execution(self, tool_name: str, duration: float):
        if tool_name not in self.execution_times:
            self.execution_times[tool_name] = []
        self.execution_times[tool_name].append(duration)

        self.call_counts[tool_name] = self.call_counts.get(tool_name, 0) + 1

    def get_stats(self, tool_name: str) -> dict:
        if tool_name not in self.execution_times:
            return {}

        times = self.execution_times[tool_name]
        return {
            "call_count": len(times),
            "avg_time": sum(times) / len(times),
            "min_time": min(times),
            "max_time": max(times)
        }

metrics = ToolMetrics()

def with_tool_logging(tool_func: Callable) -> Callable:
    @wraps(tool_func)
    async def wrapper(*args, **kwargs):
        tool_name = tool_func.__name__
        logger.info(f"Executing tool: {tool_name}")

        start_time = time.time()
        try:
            result = await tool_func(*args, **kwargs)
            duration = time.time() - start_time

            metrics.record_execution(tool_name, duration)
            logger.info(f"Tool {tool_name} completed in {duration:.2f}s")

            return result
        except Exception as e:
            logger.error(f"Tool {tool_name} failed: {e}")
            raise

    return wrapper
```

### 7. Rate Limiting and Caching

Implement rate limiting and response caching:

```python
# rate_limiter.py
import time
from functools import lru_cache
from collections import defaultdict
import hashlib

class RateLimiter:
    def __init__(self, max_calls: int, window: float):
        self.max_calls = max_calls
        self.window = window
        self.calls = defaultdict(list)

    def is_allowed(self, identifier: str) -> bool:
        now = time.time()

        # Clean old calls
        self.calls[identifier] = [
            call_time for call_time in self.calls[identifier]
            if now - call_time < self.window
        ]

        # Check limit
        if len(self.calls[identifier]) >= self.max_calls:
            return False

        self.calls[identifier].append(now)
        return True

class ResponseCache:
    def __init__(self, max_size: int = 100, ttl: int = 3600):
        self.cache = {}
        self.max_size = max_size
        self.ttl = ttl
        self.timestamps = {}

    def _generate_key(self, messages: list, tools: list) -> str:
        content = str(messages) + str(tools)
        return hashlib.sha256(content.encode()).hexdigest()

    def get(self, messages: list, tools: list) -> str:
        key = self._generate_key(messages, tools)

        if key not in self.cache:
            return None

        # Check TTL
        if time.time() - self.timestamps[key] > self.ttl:
            del self.cache[key]
            del self.timestamps[key]
            return None

        return self.cache[key]

    def set(self, messages: list, tools: list, response: str):
        key = self._generate_key(messages, tools)

        # Evict oldest if at capacity
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.timestamps, key=self.timestamps.get)
            del self.cache[oldest_key]
            del self.timestamps[oldest_key]

        self.cache[key] = response
        self.timestamps[key] = time.time()
```

---

## Performance Considerations

### AsyncIO Optimization

Configure event loop for optimal performance:

```python
import asyncio

async def optimized_main():
    loop = asyncio.get_running_loop()

    # Enable debug mode for development
    loop.set_debug(True)

    # Configure executor for CPU-bound tasks
    loop.set_default_executor(
        concurrent.futures.ThreadPoolExecutor(max_workers=4)
    )

    # Run application
    await main()
```

### Memory Management

#### Message History Truncation

```python
class MemoryOptimizedChat(Chat):
    MAX_HISTORY_SIZE = 50  # Keep last 50 messages

    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

        # Truncate history if too long
        if len(self.messages) > self.MAX_HISTORY_SIZE:
            # Keep system messages and recent messages
            system_messages = [
                m for m in self.messages
                if m.get("role") == "system"
            ]
            recent_messages = self.messages[-self.MAX_HISTORY_SIZE:]
            self.messages = system_messages + recent_messages
```

#### Document Caching Strategy

```python
from functools import lru_cache
import hashlib

class DocumentCache:
    def __init__(self, max_size: int = 100):
        self.cache = {}
        self.max_size = max_size
        self.access_times = {}

    async def get_document(self, doc_client, doc_id: str) -> str:
        # Check cache
        if doc_id in self.cache:
            self.access_times[doc_id] = time.time()
            return self.cache[doc_id]

        # Load from MCP
        content = await doc_client.read_resource(f"docs://documents/{doc_id}")

        # Cache with LRU eviction
        if len(self.cache) >= self.max_size:
            lru_doc = min(self.access_times, key=self.access_times.get)
            del self.cache[lru_doc]
            del self.access_times[lru_doc]

        self.cache[doc_id] = content
        self.access_times[doc_id] = time.time()

        return content
```

### Tool Execution Optimization

#### Parallel Tool Execution

```python
import asyncio

async def execute_tools_parallel(clients, tool_requests):
    """Execute multiple tools in parallel"""
    tasks = [
        execute_single_tool(clients, tool)
        for tool in tool_requests
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Filter out exceptions
    successful_results = [
        r for r in results
        if not isinstance(r, Exception)
    ]

    return successful_results
```

### Network Optimization

#### Connection Reuse

```python
class ConnectionPool:
    def __init__(self):
        self.connections = {}

    async def get_connection(self, server_key: str):
        if server_key not in self.connections:
            self.connections[server_key] = MCPClient(
                command="python",
                args=[f"{server_key}.py"]
            )
        return self.connections[server_key]
```

#### Timeout Configuration

```python
async def safe_tool_execution(client, tool_name, args, timeout=30):
    try:
        result = await asyncio.wait_for(
            client.call_tool(tool_name, args),
            timeout=timeout
        )
        return result
    except asyncio.TimeoutError:
        logger.error(f"Tool {tool_name} timed out")
        return {"error": "Tool execution timed out"}
```

### API Rate Limiting

Implement exponential backoff:

```python
import asyncio
import random

async def call_with_backoff(api_call, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await api_call()
        except RateLimitError:
            if attempt == max_retries - 1:
                raise

            # Exponential backoff with jitter
            delay = (2 ** attempt) * 1 + random.random()
            logger.warning(f"Rate limited, retrying in {delay:.2f}s")
            await asyncio.sleep(delay)
```

### Benchmarking and Monitoring

#### Performance Metrics Collector

```python
import time
from dataclasses import dataclass
from typing import List

@dataclass
class PerformanceMetrics:
    query_count: int = 0
    total_response_time: float = 0.0
    tool_execution_count: int = 0
    total_tool_time: float = 0.0

    def record_query(self, response_time: float):
        self.query_count += 1
        self.total_response_time += response_time

    def record_tool_execution(self, execution_time: float):
        self.tool_execution_count += 1
        self.total_tool_time += execution_time

    def get_avg_response_time(self) -> float:
        if self.query_count == 0:
            return 0.0
        return self.total_response_time / self.query_count

    def get_avg_tool_time(self) -> float:
        if self.tool_execution_count == 0:
            return 0.0
        return self.total_tool_time / self.tool_execution_count

# Usage
metrics = PerformanceMetrics()

start_time = time.time()
response = await chat.run(query)
response_time = time.time() - start_time
metrics.record_query(response_time)
```

---

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. MCP Client Connection Failures

**Symptoms:**
- Error: "Failed to connect to MCP server"
- Tools not appearing in completions

**Diagnosis:**
```python
# Test MCP server independently
import asyncio
from mcp_client import MCPClient

async def test_connection():
    try:
        async with MCPClient(command="python", args=["mcp_server.py"]) as client:
            tools = await client.list_tools()
            print(f"Connected successfully, found {len(tools)} tools")
    except Exception as e:
        print(f"Connection failed: {e}")

asyncio.run(test_connection())
```

**Solutions:**
- Verify server script exists and is executable
- Check Python/uv command is correct
- Ensure dependencies are installed
- Check server script for syntax errors

#### 2. Anthropic API Authentication Errors

**Symptoms:**
- Error: "401 Unauthorized"
- Error: "Invalid API key"

**Diagnosis:**
```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
print(f"API Key set: {bool(api_key)}")
print(f"API Key length: {len(api_key) if api_key else 0}")
```

**Solutions:**
- Verify API key in `.env` file
- Check API key hasn't expired
- Ensure no extra spaces in API key
- Regenerate API key if needed

#### 3. Document Not Found Errors

**Symptoms:**
- Error: "Document not found: xyz"
- @document references not working

**Diagnosis:**
```python
# Check document registration
async def check_documents():
    async with MCPClient(command="python", args=["mcp_server.py"]) as client:
        doc_ids = await client.read_resource("docs://documents")
        print(f"Available documents: {doc_ids}")
```

**Solutions:**
- Verify document is registered in `mcp_server.py`
- Check document file path is correct
- Ensure document file exists
- Restart MCP server after adding documents

#### 4. Tool Execution Failures

**Symptoms:**
- Tools returning errors
- Claude not invoking tools

**Diagnosis:**
```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test tool directly
async def test_tool():
    async with MCPClient(...) as client:
        result = await client.call_tool("tool_name", {"param": "value"})
        print(f"Tool result: {result}")
```

**Solutions:**
- Check tool implementation for errors
- Verify tool parameters match schema
- Ensure tool is properly registered
- Check tool execution permissions

#### 5. Auto-completion Not Working

**Symptoms:**
- Tab completion not showing resources/commands
- No suggestions appearing

**Diagnosis:**
```python
# Check completer state
print(f"Resources: {cli.completer.resources}")
print(f"Prompts: {cli.completer.prompts}")
```

**Solutions:**
- Run `await cli.initialize()` to refresh
- Check MCP server is running
- Verify resources/prompts are returned
- Check key bindings are configured

#### 6. Async/Await Runtime Errors

**Symptoms:**
- Error: "coroutine was never awaited"
- Error: "RuntimeError: This event loop is already running"

**Diagnosis:**
```python
# Check for missing await
# Bad
result = some_async_function()  # Missing await

# Good
result = await some_async_function()
```

**Solutions:**
- Ensure all async functions are awaited
- Check for nested event loops
- Verify async context manager usage
- Use `asyncio.run()` for entry point

#### 7. Memory Leaks

**Symptoms:**
- Increasing memory usage over time
- Slow performance after extended use

**Diagnosis:**
```python
import tracemalloc
import gc

tracemalloc.start()

# Run application
# ...

snapshot = tracemalloc.take_snapshot()
top_stats = snapshot.statistics('lineno')
for stat in top_stats[:10]:
    print(stat)

# Check garbage collection
print(f"GC objects: {len(gc.get_objects())}")
```

**Solutions:**
- Implement message history truncation
- Add document caching with LRU eviction
- Close MCP clients properly
- Use weak references where appropriate

#### 8. Windows-Specific Issues

**Symptoms:**
- Event loop errors on Windows
- subprocess execution failures

**Diagnosis:**
```python
import sys
print(f"Platform: {sys.platform}")
print(f"Event loop policy: {asyncio.get_event_loop_policy()}")
```

**Solutions:**
- Use `WindowsProactorEventLoopPolicy`
- Ensure proper subprocess handling
- Check path separators (backslash vs forward slash)
- Verify Python installation

### Debugging Tools

#### Logging Configuration

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# Module-specific logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
```

#### Async Debug Mode

```python
async def debug_main():
    loop = asyncio.get_running_loop()
    loop.set_debug(True)
    loop.slow_callback_duration = 0.1  # Log slow callbacks > 100ms
    await main()
```

---

## Contributing Guidelines

### Development Setup

```bash
# Clone repository
git clone <repo-url>
cd cli_project

# Create virtual environment
uv venv
source .venv/bin/activate

# Install in development mode
uv pip install -e ".[dev]"

# Run tests
pytest

# Run linting
black . isort . flake8 . mypy .
```

### Code Style Guidelines

- **Formatter**: Black with 100 character line length
- **Import Sorter**: isort with Black profile
- **Linter**: flake8 with max line length 100
- **Type Checker**: mypy with strict mode
- **Docstrings**: Google-style

### Docstring Format

```python
def process_document(doc_id: str, options: dict = None) -> str:
    """Process a document with optional configuration.

    Args:
        doc_id: The unique identifier of the document to process.
        options: Optional processing configuration. Defaults to None.

    Returns:
        The processed document content as a string.

    Raises:
        ValueError: If doc_id is not found.
        ProcessingError: If document processing fails.

    Example:
        >>> result = process_document("doc1", {"format": "markdown"})
        >>> print(result)
    """
```

### Testing Guidelines

- Write unit tests for all new functions
- Use `pytest-asyncio` for async tests
- Aim for >80% code coverage
- Mock external dependencies (API calls, file I/O)
- Test error conditions as well as success paths

### Pull Request Process

1. Create feature branch: `git checkout -b feature/your-feature`
2. Make changes with clear commit messages
3. Run tests and linting
4. Update documentation
5. Submit PR with description
6. Address review feedback

### Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

---

## Security Considerations

### API Key Management

```python
# Never hardcode API keys
# BAD
api_key = "sk-ant-..."

# GOOD
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")

# Validate API key is present
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable must be set")
```

### Input Sanitization

```python
import re

def sanitize_document_id(doc_id: str) -> str:
    """Sanitize document ID to prevent path traversal."""
    # Remove path separators
    doc_id = doc_id.replace("/", "").replace("\\", "")

    # Remove null bytes
    doc_id = doc_id.replace("\x00", "")

    # Limit length
    doc_id = doc_id[:100]

    # Allow only alphanumeric and specific characters
    if not re.match(r'^[a-zA-Z0-9_-]+$', doc_id):
        raise ValueError(f"Invalid document ID: {doc_id}")

    return doc_id
```

### Resource Access Control

```python
from functools import wraps

def require_permission(permission: str):
    """Decorator to check permissions."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Check user has permission
            if not has_permission(permission):
                raise PermissionError(f"Missing permission: {permission}")
            return await func(*args, **kwargs)
        return wrapper
    return decorator

@require_permission("read_documents")
async def read_document(doc_id: str):
    # Implementation
    pass
```

### Logging Security

```python
import logging

# Redact sensitive information from logs
class SensitiveDataFilter(logging.Filter):
    SENSITIVE_PATTERNS = [
        r'api_key["\']?\s*[:=]\s*["\']?[\w-]+["\']?',
        r'token["\']?\s*[:=]\s*["\']?[\w-]+["\']?',
    ]

    def filter(self, record):
        for pattern in self.SENSITIVE_PATTERNS:
            record.msg = re.sub(pattern, '[REDACTED]', str(record.msg))
        return True

logger = logging.getLogger(__name__)
logger.addFilter(SensitiveDataFilter())
```

### Dependency Security

```bash
# Regular security audits
pip install safety bandit

# Check for known vulnerabilities
safety check

# Run security linter
bandit -r .
```

---

## Deployment Guidelines

### Production Environment Configuration

```env
# .env.production
CLAUDE_MODEL=claude-sonnet-4-5
ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
USE_UV=1
LOG_LEVEL=INFO
MAX_CONCURRENT_REQUESTS=10
REQUEST_TIMEOUT=30
```

### Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependencies
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv pip install --system .

# Copy application
COPY . .

# Run application
CMD ["python", "main.py"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  mcp-chat:
    build: .
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - CLAUDE_MODEL=claude-sonnet-4-5
    volumes:
      - ./documents:/app/documents
    restart: unless-stopped
```

### Health Checks

```python
# health_check.py
import asyncio
from mcp_client import MCPClient
from core.claude import Claude

async def health_check():
    checks = {
        "claude_api": check_claude_api,
        "mcp_server": check_mcp_server,
        "environment": check_environment
    }

    results = {}
    for name, check in checks.items():
        try:
            results[name] = await check()
        except Exception as e:
            results[name] = {"status": "unhealthy", "error": str(e)}

    return results

async def check_claude_api():
    claude = Claude(model="claude-sonnet-4-5")
    # Simple test call
    return {"status": "healthy"}

async def check_mcp_server():
    async with MCPClient(command="python", args=["mcp_server.py"]) as client:
        tools = await client.list_tools()
        return {"status": "healthy", "tool_count": len(tools)}
```

---

## Appendix

### MCP Protocol Reference

#### Tool Schema

```typescript
interface Tool {
  name: string;
  description: string;
  inputSchema: {
    type: "object";
    properties: Record<string, {
      type: string;
      description: string;
    }>;
    required?: string[];
  };
}
```

#### Resource Schema

```typescript
interface Resource {
  uri: string;
  name: string;
  description?: string;
  mimeType?: string;
}
```

#### Prompt Schema

```typescript
interface Prompt {
  name: string;
  description?: string;
  arguments?: Array<{
    name: string;
    description?: string;
    required?: boolean;
  }>;
}
```

### Environment Variable Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | Yes | - | Anthropic API key |
| `CLAUDE_MODEL` | Yes | - | Claude model identifier |
| `USE_UV` | No | 0 | Use uv for running servers (1=yes, 0=no) |
| `LOG_LEVEL` | No | INFO | Logging level |
| `MAX_HISTORY_SIZE` | No | 50 | Maximum message history size |

### Troubleshooting Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| Connection failed | Check server script path and Python installation |
| API authentication error | Verify API key in `.env` |
| Document not found | Add document to `mcp_server.py` docs dict |
| Tools not working | Restart MCP server, check tool registration |
| Auto-completion broken | Run `await cli.initialize()` |
| Memory issues | Implement history truncation and caching |

---

**Last Updated:** June 2025
**Version:** 1.0.0
