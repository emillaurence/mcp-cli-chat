import sys
import os

# Ensure the project root is on sys.path so that imports like
# ``from mcp_client import MCPClient`` work inside tests.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
