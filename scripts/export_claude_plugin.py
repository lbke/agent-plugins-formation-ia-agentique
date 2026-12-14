#!/usr/bin/env python3

import argparse
import shutil
from pathlib import Path

from builder import iter_plugin_dirs
from package_plugin import is_allowed_for_claude

README = """# Plugins Claude (dossier généré)

Ne pas modifier à la main : ce dossier est régénéré par `just update-claude-tracked`
à partir de `plugins/`. Il ne contient que les types de fichiers acceptés par
l'annuaire de plugins Claude (voir la section "Claude" de `AGENTS.md`).
Publication : `just publish-claude-branch` pousse chaque plugin sur sa branche `claude/<plugin>`.
"""


def export_plugin(plugin_path: Path, output_dir: Path) -> Path:
    target = output_dir / plugin_path.name
    # Start from scratch so files removed from the source disappear here too
    if target.exists():
        shutil.rmtree(target)

    for file_path in sorted(plugin_path.rglob("*")):
        if file_path.is_dir() or "__pycache__" in file_path.parts:
            continue
        relative_path = file_path.relative_to(plugin_path)
        if not is_allowed_for_claude(relative_path):
            print(f"Skipped for Claude: {plugin_path.name}/{relative_path}")
            continue
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file_path, destination)

    return target


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy plugins into a Git-tracked folder restricted to the file types accepted by the Claude directory."
    )
    parser.add_argument(
        "--plugin-path",
        type=Path,
        default=Path("plugins"),
        help="Plugin directory or plugins root to export.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(".dist-claude-tracked"),
        help="Where to write the Claude plugins.",
    )
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "README.md").write_text(README, encoding="utf-8")

    for plugin_dir in iter_plugin_dirs(args.plugin_path):
        print(f"Exported Claude plugin: {export_plugin(plugin_dir, output_dir)}")


if __name__ == "__main__":
    main()
