import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ShellIconThemeTests(unittest.TestCase):
    def test_quickshell_icon_theme_pragma_is_set(self) -> None:
        source = (ROOT / "shell.qml").read_text(encoding="utf-8")
        match = re.search(
            r"^//@\s*pragma\s+IconTheme\s+(\S+)\s*$",
            source,
            flags=re.MULTILINE,
        )
        self.assertIsNotNone(
            match,
            "shell.qml must use '//@ pragma IconTheme <name>' so Quickshell's "
            "icon provider searches the configured theme, not just hicolor",
        )
        self.assertTrue(match.group(1))


if __name__ == "__main__":
    unittest.main()
