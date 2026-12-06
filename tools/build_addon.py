#!/usr/bin/env python3
"""Build a standard NVDA add-on zip from the repository files."""

from __future__ import annotations

import ast
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_po(path: Path) -> dict[str, str]:
    """Read the simple singular msgid/msgstr entries used by this add-on."""
    catalog: dict[str, str] = {}
    current_field: str | None = None
    current: dict[str, str] = {}

    def finish_entry() -> None:
        if "msgid" in current and "msgstr" in current:
            catalog[current["msgid"]] = current["msgstr"]

    for raw_line in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = raw_line.strip()
        if not line:
            finish_entry()
            current = {}
            current_field = None
            continue
        if line.startswith("#"):
            continue
        match = re.match(r"^(msgid|msgstr)\s+(.*)$", line)
        if match:
            current_field = match.group(1)
            current[current_field] = ast.literal_eval(match.group(2))
        elif line.startswith('"') and current_field:
            current[current_field] += ast.literal_eval(line)
        else:
            raise ValueError(f"Unsupported PO syntax in {path}: {raw_line}")
    return catalog


def compile_mo(catalog: dict[str, str]) -> bytes:
    """Compile a gettext catalog to the GNU MO format without extra packages."""
    entries = sorted((key.encode("utf-8"), value.encode("utf-8")) for key, value in catalog.items())
    count = len(entries)
    original_table_offset = 28
    translated_table_offset = original_table_offset + count * 8
    original_data_offset = translated_table_offset + count * 8
    original_table = bytearray()
    translated_table = bytearray()
    original_data = bytearray()
    translated_data = bytearray()

    for original, _ in entries:
        original_table.extend(struct.pack("<2I", len(original), original_data_offset + len(original_data)))
        original_data.extend(original + b"\0")
    for _, translated in entries:
        translated_table.extend(struct.pack("<2I", len(translated), original_data_offset + len(original_data) + len(translated_data)))
        translated_data.extend(translated + b"\0")

    header = struct.pack(
        "<7I",
        0x950412DE,
        0,
        count,
        original_table_offset,
        translated_table_offset,
        0,
        0,
    )
    return bytes(header + original_table + translated_table + original_data + translated_data)


def build() -> Path:
    manifest = (ROOT / "manifest.ini").read_text(encoding="utf-8")
    version_match = re.search(r'^version\s*=\s*"([0-9.]+)"\s*$', manifest, re.M)
    if not version_match:
        raise ValueError("Could not read a numeric add-on version from manifest.ini")
    version = version_match.group(1)
    required_files = [
        ROOT / "manifest.ini",
        ROOT / "COPYING.txt",
        ROOT / "globalPlugins" / "mouseAtlas.py",
        ROOT / "doc" / "en" / "readme.html",
        ROOT / "doc" / "pt_BR" / "readme.html",
        ROOT / "locale" / "pt_BR" / "manifest.ini",
        ROOT / "locale" / "pt_BR" / "LC_MESSAGES" / "nvda.po",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_files if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing required package files: " + ", ".join(missing))

    po_path = ROOT / "locale" / "pt_BR" / "LC_MESSAGES" / "nvda.po"
    mo_data = compile_mo(read_po(po_path))
    output_dir = ROOT / "dist"
    output_dir.mkdir(exist_ok=True)
    for stale_package in output_dir.glob("mouseAtlas-*.nvda-addon"):
        stale_package.unlink()
    output = output_dir / f"mouseAtlas-{version}.nvda-addon"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        package_files = [path for path in required_files if path != po_path]
        for path in package_files:
            archive.write(path, path.relative_to(ROOT).as_posix())
        archive.writestr("locale/pt_BR/LC_MESSAGES/nvda.mo", mo_data)
    return output


if __name__ == "__main__":
    result = build()
    print(result)
