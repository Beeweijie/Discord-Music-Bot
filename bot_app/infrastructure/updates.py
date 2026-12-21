"""Expose the current updater at the path checked by v1.3.0 before restart."""
from bot_app.features.updates.engine import GitHubUpdater

__all__ = ["GitHubUpdater"]
