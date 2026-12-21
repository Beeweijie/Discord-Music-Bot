"""Keep the policy path required by the v1.3.0 release manifest check."""
from bot_app.features.updates.policies import (
    DEFAULT_REPOSITORY, UpdateError, public_path, repository, version_tuple,
)

__all__ = ["DEFAULT_REPOSITORY", "UpdateError", "public_path", "repository", "version_tuple"]
