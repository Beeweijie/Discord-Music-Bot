"""Verify that releases contain the application and exclude local state."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("build_release", ROOT / "scripts/build_release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseTests(unittest.TestCase):
    def test_distribution_is_complete_and_has_no_local_state(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = release.build("v1.0.0", Path(directory))
            first = archive.read_bytes()
            self.assertEqual(first, release.build("v1.0.0", Path(directory)).read_bytes())
            with zipfile.ZipFile(archive) as bundle:
                names = {name.split("/", 1)[1] for name in bundle.namelist()}
                metadata = json.loads(bundle.read("Discord-Music-Bot-v1.0.0-windows/version.json"))
                self.assertEqual(metadata["version"], "v1.0.0")
                self.assertEqual(metadata["update_schema"], 1)
                self.assertEqual(set(metadata["files"]), names)
                # The v1.3.0 updater checks these literal paths before it can install new code.
                self.assertTrue({"main.py", "requirements.txt", "version.json", "scripts/run_bot.py",
                                 "bot_app/main.py", "bot_app/infrastructure/updates.py",
                                 "bot_app/domain/updates.py"} <= names)
                for required in ("install.bat", "start.bat", ".env.example", "main.py",
                                 "bot_app/host/web/shell/index.html", "scripts/setup_windows.ps1"):
                    self.assertIn(required, names)
                self.assertNotIn(".env", names)
                for name in names:
                    self.assertFalse(name.startswith(("data/", "runtime/", "logs/", "config/guilds/", ".venv/")), name)
                    self.assertNotIn("__pycache__", name)
                self.assertNotIn(b"\n", bundle.read("Discord-Music-Bot-v1.0.0-windows/install.bat").replace(b"\r\n", b""))
            from bot_app.features.updates.engine import extract_release
            destination = Path(directory) / "extracted"
            destination.mkdir()
            installed = extract_release(archive, destination, "v1.0.0")
            self.assertIn("bot_app/features/updates/engine.py", installed)
            self.assertIn("bot_app/host/web/server.py", installed)
            # Run the old updater's import check against the extracted ZIP, outside the checkout.
            probe = ("import bot_app.main; import bot_app.infrastructure.updates; "
                     "import scripts.run_bot; import bot_app.presentation.api.server; "
                     "from bot_app.domain.updates import UpdateError; "
                     "from bot_app.features.updates.engine import GitHubUpdater; "
                     "assert bot_app.infrastructure.updates.GitHubUpdater is GitHubUpdater")
            if sys.platform == "win32":
                probe += "; import tkinter, pystray"
            result = subprocess.run([sys.executable, "-E", "-c", probe], cwd=destination,
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
