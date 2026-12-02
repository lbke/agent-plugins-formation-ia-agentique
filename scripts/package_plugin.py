#!/usr/bin/env python3

import argparse
import zipfile
from pathlib import Path

# The Claude directory only accepts these file types from non-Verified organizations
# (no scripts, no SVG...). See AGENTS.md, "Claude" section.
CLAUDE_ALLOWED_SUFFIXES = {
    ".md", ".txt", ".json", ".yaml", ".yml",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
}
# Agent Plugins files that Claude ignores (it reads .claude-plugin/plugin.json and .mcp.json)
CLAUDE_EXCLUDED_ROOT_FILES = {"plugin.json", "mcp.json"}


def is_allowed_for_claude(relative_path: Path) -> bool:
    if len(relative_path.parts) == 1 and relative_path.name in CLAUDE_EXCLUDED_ROOT_FILES:
        return False
    return relative_path.suffix.lower() in CLAUDE_ALLOWED_SUFFIXES


def package_plugin(plugin_path: Path, output_path: Path, claude: bool = False) -> Path:
    plugin_path = plugin_path.resolve()
    if not plugin_path.exists():
        raise FileNotFoundError(f"Plugin directory not found: {plugin_path}")
    if not plugin_path.is_dir():
        raise NotADirectoryError(
            f"Plugin path is not a directory: {plugin_path}")

    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(plugin_path.rglob("*")):
            # The glob already handle nested files, skip dirs
            if file_path.is_dir():
                continue
            # TODO: if this makes the script too slow we should remove this directory from the glob earlier
            # rather than skipping from the loop
            if "__pycache__" in file_path.parts or file_path.suffix == ".pyc":
                continue
            if claude and not is_allowed_for_claude(file_path.relative_to(plugin_path)):
                print(f"Skipped for Claude: {file_path.relative_to(plugin_path)}")
                continue
            # TODO: we may need to skip "evals" too when we introduce them later on,
            # not sure if it makes sense to make them part of the plugin
            # We may even need to use a whitelist of files rather than a blacklist (removing __pycache__ etc.)
            archive.write(file_path, arcname=str(
                file_path.relative_to(plugin_path.parent)))

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Package a plugin directory into a ZIP archive for direct download or GitHub release publishing."
    )
    parser.add_argument(
        "--plugin-path",
        type=Path,
        help="Path to the plugin directory to zip.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Where to write the ZIP archive.",
    )
    parser.add_argument(
        "--claude",
        action="store_true",
        help="Only keep the file types accepted by the Claude plugin directory.",
    )
    args = parser.parse_args()

    output = package_plugin(args.plugin_path, args.output, claude=args.claude)
    print(f"Created archive: {output}")


if __name__ == "__main__":
    main()
