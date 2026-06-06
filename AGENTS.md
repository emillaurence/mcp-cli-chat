# MCP Chat Project

## Project Overview

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the Anthropic API. The application supports document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Context Protocol) architecture.

## Architecture

### Core Components

- **main.py**: Entry point that orchestrates the MCP clients and CLI application
- **core/claude.py**: Anthropic Claude API integration
- **core/cli.py**: CLI application framework
- **core/cli_chat.py**: Chat interface logic
- **core/chat.py**: Core chat functionality
- **core/tools.py**: Tool management
- **mcp_client.py**: MCP client implementation for connecting to MCP servers
- **mcp_server.py**: MCP server implementation with document storage and command handlers

### Technology Stack

- **Python**: 3.10+
- **AsyncIO**: For asynchronous operations
- **Anthropic API**: For AI model interactions
- **MCP (Model Context Protocol)**: For extensible tool integrations
- **prompt-toolkit**: For CLI interface
- **uv**: Recommended package manager (fast Python installer/resolver)

## Environment Setup

### Required Environment Variables

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
CLAUDE_MODEL=claude-sonnet-4-5  # or other Claude model
USE_UV=1  # Set to 1 to use uv for running MCP servers
```

### Installation

**Recommended (using uv):**
```bash
uv venv
source .venv/bin/activate
uv pip install -e .
uv run main.py
```

**Alternative (standard pip):**
```bash
python -m venv .venv
source .venv/bin/activate
pip install anthropic python-dotenv prompt-toolkit "mcp[cli]>=1.8.0"
python main.py
```

## Usage Patterns

### Basic Chat
- Type messages directly to interact with Claude
- Press Enter to send messages

### Document Retrieval
- Use `@document_id` syntax to include document content in queries
- Example: `Tell me about @deposition.md`

### Commands
- Use `/command_name` syntax to execute MCP server commands
- Commands auto-complete with Tab
- Example: `/format deposition.md`

## Development Guidelines

### Adding New Documents
- Edit `mcp_server.py` to add documents to the `docs` dictionary
- Follow the existing document structure pattern

### Implementing MCP Features
- Complete TODOs in `mcp_server.py` for full MCP server implementation
- Implement missing functionality in `mcp_client.py` for complete client functionality

### Code Conventions
- Use async/await for I/O operations
- Follow existing code structure in core/ modules
- Maintain separation between CLI logic (core/cli.py) and chat logic (core/cli_chat.py)
- Keep MCP client/server implementations modular

## Testing & Quality

- No linting or type checking currently implemented
- Manual testing via CLI interface
- Consider adding pytest for testing in the future
- Consider adding mypy for type checking

## Key Files to Understand

1. **main.py**: Application bootstrap and MCP client orchestration
2. **mcp_server.py**: MCP server with document storage and command handlers
3. **mcp_client.py**: MCP client for server communication
4. **core/cli_chat.py**: Chat interaction logic
5. **core/claude.py**: Anthropic API integration layer

## Common Tasks

- **Add new documents**: Modify the `docs` dict in `mcp_server.py`
- **Add new commands**: Implement command handlers in `mcp_server.py`
- **Modify chat behavior**: Edit `core/cli_chat.py`
- **Change Claude model**: Update `CLAUDE_MODEL` in `.env`
- **Add new MCP servers**: Pass server scripts as arguments to `main.py`
