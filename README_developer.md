# MCP Chat - Developer Guide

This guide is designed for developers contributing to the MCP Chat project. It covers development environment setup, architecture, testing strategies, and best practices for extending the application.

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Project Structure and File Organization](#project-structure-and-file-organization)
3. [Testing Strategies and Framework Setup](#testing-strategies-and-framework-setup)
4. [Code Style Guidelines and Conventions](#code-style-guidelines-and-conventions)
5. [CI/CD Pipeline Recommendations](#cicd-pipeline-recommendations)
6. [Module-by-Module Development Guide](#module-by-module-development-guide)
7. [Extension Points and Plugin Architecture](#extension-points-and-plugin-architecture)
8. [Debugging Tips and Tools](#debugging-tips-and-tools)

---

## Development Environment Setup

### Prerequisites

- **Python**: 3.10 or higher
- **uv**: Recommended fast Python package installer (alternative: standard pip)
- **Anthropic API Key**: Required for Claude integration

### Environment Configuration

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Configure required variables in `.env`:**
   ```env
   CLAUDE_MODEL="claude-sonnet-4-5"
   ANTHROPIC_API_KEY="<your-anthropic-api-key>"
   USE_UV=1  # Set to 1 if using uv, 0 otherwise
   ```

3. **Environment variables reference:**
   - `CLAUDE_MODEL`: Anthropic Claude model identifier (default: claude-sonnet-4-5)
   - `ANTHROPIC_API_KEY`: Your Anthropic API secret key
   - `USE_UV`: Flag to use uv for running MCP servers (1 = yes, 0 = no)

### Installation Methods

#### Method 1: Using uv (Recommended)

```bash
# Install uv if not already installed
pip install uv

# Create and activate virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies in editable mode
uv pip install -e .

# Run the application
uv run main.py
```

#### Method 2: Standard pip

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install anthropic python-dotenv prompt-toolkit "mcp[cli]>=1.8.0"

# Run the application
python main.py
```

### Development Dependencies

For a complete development setup, consider adding these optional packages:

```bash
# Testing
pip install pytest pytest-asyncio pytest-cov

# Code quality
pip install black isort flake8 mypy

# Type stubs
pip install types-requests
```

### Running with Additional MCP Servers

You can pass additional MCP server scripts as command-line arguments:

```bash
uv run main.py custom_mcp_server.py another_server.py
```

---

## Project Structure and File Organization

```
mcp-cli-chat/
├── .env                      # Environment variables (not in git)
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore patterns
├── pyproject.toml            # Project metadata and dependencies
├── uv.lock                   # uv lock file for reproducible builds
├── README.md                 # User-facing documentation
├── README_developer.md       # This developer guide
├── README_technical.md       # Technical architecture documentation
├── README_user.md            # Beginner's guide
├── AGENTS.md                 # Agent-specific documentation
├── main.py                   # Application entry point
├── mcp_client.py             # MCP client implementation
├── mcp_server.py             # MCP server with document storage
├── core/                     # Core application modules
│   ├── __init__.py
│   ├── chat.py               # Core chat logic
│   ├── claude.py             # Anthropic Claude API integration
│   ├── cli.py                # CLI application framework
│   ├── cli_chat.py           # Chat interface logic
│   └── tools.py              # Tool management
└── .venv/                    # Virtual environment (not in git)
```

### File Responsibilities

- **main.py**: Application bootstrap, MCP client orchestration, and async entry point
- **mcp_client.py**: MCP protocol client for connecting to MCP servers
- **mcp_server.py**: MCP server implementation with document storage and command handlers
- **core/chat.py**: Core chat logic and message management
- **core/claude.py**: Anthropic API integration layer
- **core/cli.py**: CLI interface, auto-completion, and user interaction
- **core/cli_chat.py**: Chat-specific CLI logic bridging CLI and chat modules
- **core/tools.py**: Tool management and execution across MCP clients

### Key Design Patterns

- **Async/Await**: All I/O operations use async patterns
- **Context Managers**: MCP clients use async context managers for cleanup
- **Separation of Concerns**: CLI logic separated from chat logic
- **Dependency Injection**: Services injected through constructors
- **Plugin Architecture**: MCP servers as pluggable components

---

## Testing Strategies and Framework Setup

### Current Status

The project currently has **no automated tests implemented**. This section provides recommendations for establishing a comprehensive testing strategy.

### Recommended Testing Framework

**pytest** is recommended for its async support and extensive plugin ecosystem:

```bash
# Install testing dependencies
pip install pytest pytest-asyncio pytest-cov pytest-mock
```

### Test Structure

```
tests/
├── __init__.py
├── conftest.py                    # pytest fixtures and configuration
├── test_main.py                   # Entry point tests
├── test_mcp_client.py             # MCP client tests
├── test_mcp_server.py             # MCP server tests
├── core/
│   ├── test_chat.py               # Chat logic tests
│   ├── test_claude.py             # Claude API tests
│   ├── test_cli.py                # CLI framework tests
│   ├── test_cli_chat.py           # CLI chat integration tests
│   └── test_tools.py              # Tool management tests
└── fixtures/
    ├── test_docs.py               # Test document fixtures
    └── mock_servers.py            # Mock MCP servers
```

### Test Categories

#### 1. Unit Tests

Test individual components in isolation:

```python
# tests/core/test_tools.py
import pytest
from core.tools import ToolManager

@pytest.mark.asyncio
async def test_tool_execution():
    # Test tool execution logic
    pass

@pytest.mark.asyncio
async def test_tool_error_handling():
    # Test error scenarios
    pass
```

#### 2. Integration Tests

Test component interactions:

```python
# tests/test_mcp_client.py
import pytest
from mcp_client import MCPClient

@pytest.mark.asyncio
async def test_mcp_client_connection():
    async with MCPClient(command="python", args=["mcp_server.py"]) as client:
        tools = await client.list_tools()
        assert len(tools) > 0
```

#### 3. End-to-End Tests

Test full user flows:

```python
# tests/test_e2e.py
import pytest
from main import main

@pytest.mark.asyncio
async def test_basic_chat_flow():
    # Test complete chat interaction
    pass
```

### pytest Configuration

Create `pytest.ini`:

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --strict-markers
    --cov=.
    --cov-report=html
    --cov-report=term-missing
asyncio_mode = auto
```

### Test Fixtures Example

```python
# tests/conftest.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from core.claude import Claude

@pytest.fixture
def mock_claude():
    """Mock Claude service for testing"""
    claude = MagicMock(spec=Claude)
    claude.chat = AsyncMock()
    return claude

@pytest.fixture
def sample_docs():
    """Sample document fixtures"""
    return {
        "test_doc.md": "Test content",
        "another_doc.pdf": "PDF content"
    }
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/core/test_chat.py

# Run with coverage
pytest --cov=. --cov-report=html

# Run async tests only
pytest -m asyncio
```

### Mocking External Dependencies

For Anthropic API testing, use mocks:

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_claude_interaction():
    with patch('core.claude.Claude.chat') as mock_chat:
        mock_chat.return_value = MagicMock(
            stop_reason="end_turn",
            content=[{"type": "text", "text": "Test response"}]
        )
        # Test logic
```

---

## Code Style Guidelines and Conventions

### Current Status

The project currently has **no linting or type checking implemented**. This section provides recommended conventions.

### Recommended Tools

```bash
# Code formatting
pip install black isort

# Linting
pip install flake8 pylint

# Type checking
pip install mypy

# Import sorting
pip install isort
```

### Code Style Configuration

#### Black Configuration (`.black.toml`)

```toml
[tool.black]
line-length = 100
target-version = ['py310']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | build
  | dist
)/
'''
```

#### isort Configuration (`.isort.cfg`)

```ini
[settings]
profile = "black"
line_length = 100
multi_line_output = 3
include_trailing_comma = true
force_grid_wrap = 0
use_parentheses = true
ensure_newline_before_comments = true
```

#### flake8 Configuration (`.flake8`)

```ini
[flake8]
max-line-length = 100
extend-ignore = E203, W503
exclude = .git,__pycache__,.venv,build,dist
per-file-ignores =
    __init__.py:F401
```

#### mypy Configuration (`.mypy.ini`)

```ini
[mypy]
python_version = 3.10
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
strict_equality = true

[[mypy.tests]]
disallow_untyped_defs = false
```

### Code Conventions

#### 1. Async/Await Patterns

All I/O operations should be async:

```python
# Good
async def fetch_data():
    result = await some_async_operation()
    return result

# Bad
def fetch_data():
    result = some_sync_operation()
    return result
```

#### 2. Type Hints

Use type hints for all function signatures:

```python
from typing import Optional, List, Dict
from anthropic.types import MessageParam

async def process_message(
    message: str,
    context: Optional[Dict[str, str]] = None
) -> List[MessageParam]:
    """Process a message with optional context."""
    pass
```

#### 3. Docstrings

Use Google-style docstrings:

```python
def calculate_total(items: List[Dict]) -> float:
    """Calculate the total cost of items.

    Args:
        items: List of item dictionaries with 'price' and 'quantity' keys.

    Returns:
        The total cost as a float.

    Raises:
        ValueError: If items list is empty.
    """
    if not items:
        raise ValueError("Items list cannot be empty")
    return sum(item['price'] * item['quantity'] for item in items)
```

#### 4. Error Handling

Use specific exceptions and proper error messages:

```python
# Good
if doc_id not in docs:
    raise ValueError(f"Document with id {doc_id} not found")

# Bad
if doc_id not in docs:
    raise Exception("Error")
```

#### 5. Context Managers

Use context managers for resource management:

```python
# Good
async with MCPClient(command="uv", args=["run", "server.py"]) as client:
    tools = await client.list_tools()

# Bad
client = MCPClient(command="uv", args=["run", "server.py"])
await client.connect()
# Missing cleanup
```

#### 6. Imports

Group imports logically:

```python
# Standard library imports
import asyncio
import sys
from contextlib import AsyncExitStack

# Third-party imports
from dotenv import load_dotenv
from anthropic.types import MessageParam

# Local imports
from core.claude import Claude
from mcp_client import MCPClient
```

### Pre-commit Hooks

Set up pre-commit hooks for automated quality checks (`.pre-commit-config.yaml`):

```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.1.1
    hooks:
      - id: black

  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 7.0.0
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
        additional_dependencies: [types-requests]
```

Install pre-commit:

```bash
pip install pre-commit
pre-commit install
```

---

## CI/CD Pipeline Recommendations

### Recommended CI Platforms

- **GitHub Actions** (if using GitHub)
- **GitLab CI** (if using GitLab)
- **CircleCI**

### GitHub Actions Workflow Example

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12"]

    steps:
    - uses: actions/checkout@v4

    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install uv
      run: pip install uv

    - name: Install dependencies
      run: |
        uv venv
        source .venv/bin/activate
        uv pip install -e ".[dev]"

    - name: Run linting
      run: |
        source .venv/bin/activate
        black --check .
        isort --check-only .
        flake8 .

    - name: Run type checking
      run: |
        source .venv/bin/activate
        mypy .

    - name: Run tests
      run: |
        source .venv/bin/activate
        pytest --cov=. --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        files: ./coverage.xml

  security:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4

    - name: Run security scan
      uses: PyCQA/bandit-action@main
      with:
        args: "-r ."

    - name: Check dependencies
      run: |
        pip install safety
        safety check
```

### Pre-commit CI

Add to `.pre-commit-config.yaml`:

```yaml
ci:
  autofix_commit_msg: |
    [pre-commit.ci] auto fixes from pre-commit.com hooks

    for more information, see https://pre-commit.ci
  autofix_prs: true
  autoupdate_branch: ''
  autoupdate_commit_msg: '[pre-commit.ci] pre-commit autoupdate'
  autoupdate_schedule: weekly
  skip: []
  submodules: false
```

### Deployment Pipeline

For production deployments, consider adding:

```yaml
jobs:
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'

    steps:
    - uses: actions/checkout@v4

    - name: Build package
      run: |
        uv build

    - name: Publish to PyPI
      uses: pypa/gh-action-pypi-publish@release/v1
      with:
        password: ${{ secrets.PYPI_API_TOKEN }}
```

### Environment-Specific Pipelines

Consider separate pipelines for:
- **Development**: Fast feedback, no deployment
- **Staging**: Full test suite, staging deployment
- **Production**: Full security scan, production deployment

### Quality Gates

Implement quality gates:
- Minimum test coverage: 80%
- No critical security vulnerabilities
- All lint checks passing
- Type checking passing

---

## Module-by-Module Development Guide

### 1. main.py - Application Entry Point

**Purpose**: Bootstraps the application, manages MCP clients, and starts the CLI.

**Key Components**:
- Environment variable validation
- MCP client initialization
- Async event loop setup
- Windows compatibility handling

**Development Guidelines**:
- Keep initialization logic minimal
- Use async context managers for cleanup
- Validate environment variables early
- Maintain Windows compatibility for event loops

**Extending**:
```python
# To add new MCP clients
async def main():
    # Existing initialization...

    # Add new client
    custom_client = await stack.enter_async_context(
        MCPClient(command="uv", args=["run", "custom_server.py"])
    )
    clients["custom_client"] = custom_client

    # Rest of initialization...
```

### 2. mcp_client.py - MCP Protocol Client

**Purpose**: Implements the MCP client protocol for server communication.

**Key Components**:
- Connection management
- Tool invocation
- Resource reading
- Prompt handling
- Session lifecycle

**Development Guidelines**:
- Always use async context managers
- Implement proper error handling
- Support both uv and python execution
- Maintain connection state properly

**Testing Strategy**:
- Mock the stdio transport
- Test connection lifecycle
- Verify tool call serialization
- Test error scenarios

**Extending**:
```python
# To add new MCP operations
class MCPClient:
    async def custom_operation(self, params: dict) -> Any:
        """Custom MCP operation."""
        return await self.session().call_tool("custom_tool", params)
```

### 3. mcp_server.py - Document MCP Server

**Purpose**: Implements an MCP server with document storage and command handlers.

**Key Components**:
- Document storage (`docs` dictionary)
- Tool definitions (read, edit documents)
- Resource definitions (list, fetch documents)
- Prompt definitions (format documents)

**Development Guidelines**:
- Use FastMCP decorators for MCP features
- Implement proper error handling for missing documents
- Add descriptive docstrings for tools
- Complete TODO items for full functionality

**Current TODOs**:
1. Implement document reading tool (partially done)
2. Implement document summarization prompt

**Extending**:
```python
# To add new documents
docs["new_doc.md"] = "Document content"

# To add new tools
@mcp.tool(
    name="search_docs",
    description="Search documents by keyword"
)
def search_documents(keyword: str = Field(description="Search keyword")):
    results = {k: v for k, v in docs.items() if keyword.lower() in v.lower()}
    return results

# To add new prompts
@mcp.prompt(
    name="summarize",
    description="Summarize the contents of a document"
)
def summarize_document(doc_id: str = Field(description="Document ID")):
    prompt = f"Summarize the document with ID: {doc_id}"
    return [base.UserMessage(prompt)]
```

### 4. core/chat.py - Core Chat Logic

**Purpose**: Manages chat interactions and message handling.

**Key Components**:
- Message history management
- Query processing
- Tool execution orchestration
- Response handling

**Development Guidelines**:
- Maintain message history integrity
- Handle tool use responses properly
- Support multi-turn conversations
- Separate text responses from tool calls

**Extending**:
```python
# To add custom message processing
async def _process_query(self, query: str):
    # Add preprocessing
    processed_query = self.preprocess_query(query)
    self.messages.append({"role": "user", "content": processed_query})

def preprocess_query(self, query: str) -> str:
    """Custom query preprocessing."""
    # Add custom logic
    return query
```

### 5. core/claude.py - Anthropic API Integration

**Purpose**: Wraps the Anthropic Claude API for AI model interactions.

**Key Components**:
- API client initialization
- Message formatting
- Tool call handling
- Response parsing

**Development Guidelines**:
- Handle API errors gracefully
- Support multiple model versions
- Implement rate limiting if needed
- Cache responses when appropriate

**Extending**:
```python
# To add custom Claude operations
class Claude:
    async def chat_with_system_prompt(
        self,
        messages: list[MessageParam],
        system_prompt: str,
        tools: list
    ):
        """Chat with custom system prompt."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
            tools=tools
        )
        return response
```

### 6. core/cli.py - CLI Framework

**Purpose**: Provides the CLI interface with auto-completion and user interaction.

**Key Components**:
- Prompt session management
- Auto-completion logic
- Key bindings
- Style configuration
- History management

**Development Guidelines**:
- Keep UI logic separate from business logic
- Support both commands and resource completion
- Handle keyboard interrupts gracefully
- Maintain responsive UI

**Extending**:
```python
# To add new key bindings
@self.kb.add("c-q")
def _(event):
    """Quit application."""
    event.app.exit(result=None)

# To add new completion logic
def get_completions(self, document, complete_event):
    # Add custom completion rules
    if document.text.startswith("!"):
        # Handle custom prefix
        pass
```

### 7. core/cli_chat.py - CLI Chat Integration

**Purpose**: Bridges CLI framework with chat logic.

**Key Components**:
- Command execution
- Document reference handling
- Prompt management
- Resource listing

**Development Guidelines**:
- Parse user input correctly
- Handle both @ and / syntax
- Maintain separation from core chat
- Provide clear error messages

**Extending**:
```python
# To add new command syntax
async def run(self, user_input: str):
    if user_input.startswith("!"):
        # Handle custom command syntax
        return await self.handle_custom_command(user_input)
    # Existing logic...
```

### 8. core/tools.py - Tool Management

**Purpose**: Manages tool discovery and execution across MCP clients.

**Key Components**:
- Tool aggregation
- Tool execution
- Result formatting
- Error handling

**Development Guidelines**:
- Aggregate tools from all clients
- Handle tool execution failures gracefully
- Format results consistently
- Support parallel execution when beneficial

**Extending**:
```python
# To add custom tool filtering
@staticmethod
async def get_tools_by_category(clients: dict, category: str):
    """Get tools filtered by category."""
    all_tools = await ToolManager.get_all_tools(clients)
    return [t for t in all_tools if t.category == category]
```

---

## Extension Points and Plugin Architecture

### MCP Server Plugins

The application uses MCP (Model Context Protocol) for extensibility. New functionality can be added by creating custom MCP servers.

#### Creating a Custom MCP Server

```python
# custom_mcp_server.py
from mcp.server.fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP("CustomPlugin", log_level="ERROR")

@mcp.tool(
    name="custom_operation",
    description="Perform a custom operation"
)
def custom_tool(
    param: str = Field(description="Operation parameter")
):
    """Custom tool implementation."""
    result = perform_custom_logic(param)
    return result

@mcp.resource("custom://data")
def get_custom_data():
    """Provide custom data resource."""
    return {"key": "value"}

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

#### Registering Custom Servers

Pass custom server scripts as command-line arguments:

```bash
uv run main.py custom_mcp_server.py another_plugin.py
```

Or modify `main.py` to register servers programmatically:

```python
async def main():
    # Existing initialization...

    # Add custom server
    custom_client = await stack.enter_async_context(
        MCPClient(command="uv", args=["run", "custom_mcp_server.py"])
    )
    clients["custom_client"] = custom_client

    # Rest of initialization...
```

### Tool Extensions

Tools are discovered dynamically from MCP servers. To add new tools:

1. Define the tool in an MCP server
2. The tool will be automatically discovered by `ToolManager.get_all_tools()`
3. Claude can then invoke the tool as needed

### Resource Extensions

Resources are also discovered from MCP servers. To add new resources:

```python
@mcp.resource("custom://resource/{id}")
def get_resource(id: str):
    """Resource handler."""
    return fetch_resource(id)
```

Resources can then be referenced using the `@` syntax in the CLI.

### Prompt Extensions

Prompts define reusable command templates. To add new prompts:

```python
@mcp.prompt(
    name="custom_command",
    description="Custom command description"
)
def custom_prompt(
    param: str = Field(description="Parameter description")
):
    prompt = f"Execute custom operation with {param}"
    return [base.UserMessage(prompt)]
```

Prompts can be invoked using the `/` syntax in the CLI.

### Extension Points Summary

| Extension Point | Location | Syntax | Use Case |
|----------------|----------|--------|----------|
| MCP Servers | Separate files | Command-line args | Major new functionality |
| Tools | MCP servers | Automatic | AI-invocable operations |
| Resources | MCP servers | `@resource_id` | Data retrieval |
| Prompts | MCP servers | `/prompt_name` | Command templates |

### Plugin Best Practices

1. **Isolation**: Each plugin should be self-contained
2. **Error Handling**: Plugins should handle their own errors gracefully
3. **Documentation**: Provide clear descriptions for tools and prompts
4. **Testing**: Test plugins independently
5. **Versioning**: Consider version compatibility for plugins

### Example: File System Plugin

```python
# filesystem_mcp_server.py
from mcp.server.fastmcp import FastMCP
from pydantic import Field
import os

mcp = FastMCP("FileSystem", log_level="ERROR")

@mcp.tool(
    name="read_file",
    description="Read contents of a file"
)
def read_file(
    path: str = Field(description="File path to read")
):
    """Read file contents."""
    with open(path, 'r') as f:
        return f.read()

@mcp.tool(
    name="list_directory",
    description="List directory contents"
)
def list_directory(
    path: str = Field(description="Directory path")
):
    """List directory contents."""
    return os.listdir(path)

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

Usage:
```bash
uv run main.py filesystem_mcp_server.py
```

---

## Debugging Tips and Tools

### Debugging Configuration

#### 1. Python Debugger (pdb)

Add breakpoints in your code:

```python
import pdb; pdb.set_trace()
```

Or use the more modern ipdb:

```bash
pip install ipdb
import ipdb; ipdb.set_trace()
```

#### 2. VS Code Debugging

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/main.py",
            "console": "integratedTerminal",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        },
        {
            "name": "Python: Attach",
            "type": "debugpy",
            "request": "attach",
            "connect": {
                "host": "localhost",
                "port": 5678
            }
        }
    ]
}
```

#### 3. Logging Configuration

Add logging to modules:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

async def some_function():
    logger.debug("Starting function")
    try:
        result = await some_operation()
        logger.info(f"Operation successful: {result}")
    except Exception as e:
        logger.error(f"Operation failed: {e}", exc_info=True)
```

### Common Debugging Scenarios

#### 1. MCP Connection Issues

**Symptom**: MCP client fails to connect

**Debug Steps**:
```python
# Add logging to mcp_client.py
async def connect(self):
    logger.debug(f"Connecting to {self._command} {' '.join(self._args)}")
    try:
        server_params = StdioServerParameters(
            command=self._command,
            args=self._args,
            env=self._env,
        )
        # ... rest of connection logic
        logger.debug("Connection successful")
    except Exception as e:
        logger.error(f"Connection failed: {e}", exc_info=True)
        raise
```

**Common Causes**:
- Wrong command/args for uv vs python
- Server script not found
- Environment variables missing
- Permission issues

#### 2. Async Task Issues

**Symptom**: Async tasks hanging or not completing

**Debug Steps**:
```python
# Use asyncio debug mode
import asyncio

async def main():
    loop = asyncio.get_running_loop()
    loop.set_debug(True)
    # ... your code
```

**Common Causes**:
- Missing await on coroutines
- Task not properly scheduled
- Event loop policy issues (Windows)

#### 3. Tool Execution Failures

**Symptom**: Tools not executing or returning errors

**Debug Steps**:
```python
# Add logging in tools.py
@staticmethod
async def execute_tool_requests(clients, response):
    logger.debug(f"Executing {len(response.content)} tool requests")
    for content in response.content:
        if content.type == "tool_use":
            logger.debug(f"Executing tool: {content.name}")
            try:
                result = await execute_single_tool(clients, content)
                logger.debug(f"Tool result: {result}")
            except Exception as e:
                logger.error(f"Tool execution failed: {e}", exc_info=True)
```

### Debugging Tools

#### 1. Asyncio Inspector

Monitor async tasks:

```python
import asyncio

async def debug_tasks():
    tasks = asyncio.all_tasks()
    for task in tasks:
        print(f"Task: {task.get_name()}, Done: {task.done()}")
```

#### 2. Memory Profiling

```bash
pip install memory-profiler

# Add decorator to functions
from memory_profiler import profile

@profile
async def memory_intensive_function():
    # Your code
    pass
```

#### 3. Performance Profiling

```bash
pip install py-spy

# Profile running process
py-spy top --pid <PID>

# Record performance
py-spy record -o profile.svg --pid <PID>
```

### MCP Server Debugging

#### 1. Standalone Server Testing

Test MCP servers independently:

```python
# test_mcp_server.py
import asyncio
from mcp_client import MCPClient

async def test_server():
    async with MCPClient(
        command="python",
        args=["mcp_server.py"]
    ) as client:
        tools = await client.list_tools()
        print(f"Available tools: {[t.name for t in tools]}")

        prompts = await client.list_prompts()
        print(f"Available prompts: {[p.name for p in prompts]}")

if __name__ == "__main__":
    asyncio.run(test_server())
```

#### 2. MCP Protocol Inspection

Enable MCP logging:

```python
# In mcp_server.py
import logging
logging.basicConfig(level=logging.DEBUG)

mcp = FastMCP("DocumentMCP", log_level="DEBUG")  # Change from ERROR
```

### Common Issues and Solutions

#### Issue: "Event loop is closed"

**Solution**:
```python
# Ensure proper cleanup
async with AsyncExitStack() as stack:
    # Your code
# Automatically handles cleanup
```

#### Issue: "ImportError" for MCP modules

**Solution**:
```bash
# Reinstall dependencies
uv pip install -e .

# Or with pip
pip install --force-reinstall "mcp[cli]==1.8.0"
```

#### Issue: Tools not appearing in completions

**Solution**:
```python
# Debug tool discovery
async def debug_tools():
    tools = await ToolManager.get_all_tools(clients)
    print(f"Discovered tools: {[t.name for t in tools]}")
    print(f"Tool details: {tools}")
```

### Performance Debugging

#### 1. Measure Response Times

```python
import time

async def timed_operation():
    start = time.time()
    result = await some_operation()
    duration = time.time() - start
    logger.info(f"Operation took {duration:.2f}s")
    return result
```

#### 2. Profile Async Operations

```bash
pip install aiodebug

# Add to your code
from aiodebug import log_slow_callbacks
log_slow_callbacks.enable(0.1)  # Log callbacks > 100ms
```

### Debugging Checklist

- [ ] Enable logging in relevant modules
- [ ] Verify environment variables are set
- [ ] Check MCP server is running independently
- [ ] Test components in isolation
- [ ] Verify async/await usage
- [ ] Check for resource leaks (connections, files)
- [ ] Monitor memory usage
- [ ] Profile slow operations
- [ ] Test error handling paths

### Production Debugging

For production issues:

1. **Structured Logging**: Use JSON-formatted logs
2. **Error Tracking**: Integrate Sentry or similar
3. **Metrics**: Add Prometheus metrics for monitoring
4. **Distributed Tracing**: Use OpenTelemetry for request tracing

```python
# Example: Sentry integration
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
)
```

---

## Additional Resources

### Documentation

- [Anthropic API Documentation](https://docs.anthropic.com/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [prompt-toolkit Documentation](https://python-prompt-toolkit.readthedocs.io/)
- [uv Documentation](https://github.com/astral-sh/uv)

### Community

- Anthropic Discord
- MCP GitHub Discussions
- Python AsyncIO Documentation

### Related Projects

- Other MCP servers and clients
- Claude API examples
- CLI application best practices

---

## Contributing Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Update documentation
6. Submit a pull request

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
- [ ] All tests passing
- [ ] Type checking passing

### Getting Help

- Open an issue for bugs
- Use discussions for questions
- Check existing issues first
- Provide minimal reproducer for bugs

---

**Last Updated**: June 2025
**Maintained by**: MCP Chat Development Team
