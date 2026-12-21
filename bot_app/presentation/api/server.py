"""Keep the web server import used by the v1.3.0 update smoke test."""
from bot_app.host.web.server import create_app, start_server

__all__ = ["create_app", "start_server"]
