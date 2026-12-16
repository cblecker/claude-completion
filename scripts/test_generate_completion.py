#!/usr/bin/env python3
"""Unit tests for generate_completion.validate() and check_version."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_version import main as check_version  # noqa: E402
from generate_completion import validate  # noqa: E402


def data(version="2.1.337", path="claude mcp", sub="add", flag="--output-format", short="-o", choice="stream-json"):
    return {
        "version": version,
        "commands": {
            path: {
                "subcommands": [sub],
                "flags": {flag: {"type": "choices", "short": short, "choices": [choice]}},
            }
        },
    }


class ValidateTest(unittest.TestCase):
    def test_accepts_real_tokens(self):
        self.assertEqual(validate(data()), [])
        self.assertEqual(validate(data(version="2.2.0-beta.1", choice="acceptEdits")), [])

    def test_rejects_unsafe_tokens(self):
        cases = {
            "version newline": {"version": "2.1.337\nrm -rf"},
            "version not semver": {"version": "latest"},
            "path substitution": {"path": "claude $(id)"},
            "subcommand backtick": {"sub": "`id`"},
            "flag semicolon": {"flag": "--x;id"},
            "short with space": {"short": "-o x"},
            "choice substitution": {"choice": "$(id)"},
            "choice with space": {"choice": "a b"},
            "choice with quote": {"choice": 'a"b'},
        }
        for name, kwargs in cases.items():
            with self.subTest(name):
                self.assertNotEqual(validate(data(**kwargs)), [])


class CheckVersionTest(unittest.TestCase):
    def check(self, version_bytes):
        with tempfile.TemporaryDirectory() as tmp:
            version_path = os.path.join(tmp, "VERSION")
            data_path = os.path.join(tmp, "data.json")
            with open(version_path, "wb") as f:
                f.write(version_bytes)
            with open(data_path, "w") as f:
                json.dump({"version": "2.1.337"}, f)
            check_version(version_path, data_path)

    def test_accepts_matching_version(self):
        self.check(b"2.1.337\n")

    def test_rejects_bad_version_file(self):
        for name, content in {"crlf": b"2.1.337\r\n", "mismatch": b"2.1.338\n"}.items():
            with self.subTest(name), self.assertRaises(SystemExit):
                self.check(content)


if __name__ == "__main__":
    unittest.main()
