#!/usr/bin/env python3
"""Check that the VERSION file is a single safe version equal to the JSON's."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_completion import VERSION_RE  # noqa: E402


def main(version_path, data_path):
    with open(version_path, newline="") as f:
        raw = f.read()
    with open(data_path) as f:
        data_version = json.load(f).get("version")
    version = raw.removesuffix("\n")
    if not VERSION_RE.fullmatch(version) or version != data_version:
        sys.exit(f"{version_path}: {raw!r} is not a version matching {data_path} ({data_version!r})")


if __name__ == "__main__":
    main(*sys.argv[1:])
