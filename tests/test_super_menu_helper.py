from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "super_menu_helper", ROOT / "scripts" / "super_menu_helper.py"
)
helper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(helper)


class FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    def read(self) -> bytes:
        return self.payload


class BrowserCommandTests(unittest.TestCase):
    def test_wrapped_desktop_exec_keeps_flags_and_drops_url_field(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            apps = Path(tmp) / "applications"
            apps.mkdir()
            (apps / "wrapped.desktop").write_text(
                "[Desktop Entry]\nExec=flatpak run org.mozilla.firefox %u\n", encoding="utf-8"
            )
            with patch.dict(os.environ, {"XDG_DATA_HOME": tmp}), patch.object(
                helper.subprocess, "check_output", return_value="wrapped.desktop"
            ), patch.object(helper.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}"):
                cmd = helper.get_default_browser_cmd()

        self.assertEqual(cmd, ["flatpak", "run", "org.mozilla.firefox"])


class PrivateCacheTests(unittest.TestCase):
    def test_token_cache_is_created_private(self) -> None:
        html = b'<html>"accessToken":"tok123"</html>'
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "token.json"
            with patch.object(helper, "TOKEN_CACHE", cache), patch.object(
                helper.urllib.request, "urlopen", return_value=FakeResponse(html)
            ):
                token = helper.get_spotify_token(force_refresh=True)

            self.assertEqual(token, "tok123")
            self.assertEqual(cache.stat().st_mode & 0o777, 0o600)

    def test_search_cache_is_created_private(self) -> None:
        payload = {
            "data": {
                "searchV2": {
                    "tracksV2": {
                        "items": [
                            {
                                "item": {
                                    "data": {
                                        "uri": "spotify:track:1",
                                        "name": "Song",
                                        "artists": {"items": []},
                                        "albumOfTrack": {"name": "Album"},
                                    }
                                }
                            }
                        ]
                    }
                }
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp) / "search.json"
            with patch.object(helper, "SEARCH_CACHE", cache), patch.object(
                helper, "resolve_spotify_search_hash", return_value="hash"
            ), patch.object(helper, "get_spotify_token", return_value="tok"), patch.object(
                helper.urllib.request, "urlopen", return_value=FakeResponse(json.dumps(payload).encode())
            ):
                tracks = helper.search_spotify_tracks("Song")

            self.assertEqual([track["name"] for track in tracks], ["Song"])
            self.assertEqual(cache.stat().st_mode & 0o777, 0o600)

    def test_queue_file_is_created_private(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            queue_file = Path(tmp) / "queue.json"
            with patch.object(helper, "QUEUE_FILE", queue_file), patch.object(
                helper, "ensure_queue_daemon"
            ), patch.object(helper, "notify"), patch.object(helper, "record_history"):
                helper.queue_track("spotify:track:1")

            self.assertEqual(json.loads(queue_file.read_text())[0]["uri"], "spotify:track:1")
            self.assertEqual(queue_file.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
