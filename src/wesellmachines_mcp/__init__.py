"""WeSellMachines.com MCP server and CLI."""

from .client import WSMClient, WSMClientError

__all__ = ["WSMClient", "WSMClientError", "__version__"]
__version__ = "0.1.0"
