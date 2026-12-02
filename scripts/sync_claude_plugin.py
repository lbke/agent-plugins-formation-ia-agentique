#!/usr/bin/env python3

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from builder import iter_plugin_dirs


CLAUDE_MANIFEST_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "icon",
    "supportUrl",
    "privacyPolicyUrl",
    "termsOfServiceUrl",
    "documentationUrl",
    "defaultEnabled",
    "dependencies",
    "settings",
    "userConfig",
    "channels",
    "skills",
    "commands",
    "agents",
    "hooks",
    "mcpServers",
    "lspServers",
    "outputStyles",
    "workflows",
    "experimental",
}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Missing JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def get_openai_interface(agent_data: dict[str, Any]) -> dict[str, Any]:
    """
    Agent plugin "com.openai.interface" is the source of truth 
    for most fields you need to publish a plugin elsewhere
    icons, documentation URLs etc.

    """
    extensions = agent_data.get("extensions") or {}
    openai_extension = extensions.get("com.openai") or {}
    interface = openai_extension.get("interface") or {}
    return interface if isinstance(interface, dict) else {}


def build_sync_map(agent_data: dict[str, Any]) -> dict[str, Any]:
    sync_map: dict[str, Any] = {}
    openai_interface = get_openai_interface(agent_data)

    # Fields that can be defined in both agent plugin default fields and openai interface
    # #agent plugin has priority
    author = agent_data.get("author")
    if isinstance(author, dict) and author.get("name"):
        normalized_author: dict[str, Any] = {"name": author["name"]}
        if author.get("url"):
            normalized_author["url"] = author["url"]
        if author.get("email"):
            normalized_author["email"] = author["email"]
        sync_map["author"] = normalized_author
    homepage = agent_data.get("homepage")
    if homepage is not None:
        sync_map["homepage"] = homepage
    elif openai_interface["websiteURL"]:
        sync_map["homepage"] = openai_interface["websiteURL"]

    # Agent plugin keys
    for claude_key, agent_plugin_key in (
        ("license", "license"),
        ("repository", "repository"),
        ("keywords", "keywords"),
        ("version", "version"),
        ("description", "description")
    ):
        value = agent_data.get(agent_plugin_key)
        if value:
            sync_map[claude_key] = value

    # Open Ai interface keys
    for claude_key, openai_interface_key in (
        ("displayName", "displayName"),
        ("supportUrl", "supportURL"),
        ("privacyPolicyUrl", "privacyPolicyURL"),
        ("termsOfServiceUrl", "termsOfServiceURL"),
    ):
        value = openai_interface.get(openai_interface_key)
        if value:
            sync_map[claude_key] = value

    return sync_map


def sync_claude_icon(plugin_dir: Path, agent_data: dict[str, Any], check: bool) -> str | None:
    """
    The Claude directory expects the icon at .claude-plugin/icon.png (or icon.jpg):
    copy the OpenAI interface logo there and return the path for "icon".
    """
    logo = get_openai_interface(agent_data).get("logo")
    if not logo:
        return None
    source = plugin_dir / logo
    suffix = ".jpg" if source.suffix.lower() in {".jpg", ".jpeg"} else ".png"
    if source.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError(f"Claude icon must be a PNG or JPEG: {source}")
    target = plugin_dir / ".claude-plugin" / f"icon{suffix}"
    if not target.exists() or target.read_bytes() != source.read_bytes():
        if check:
            print(f"Claude icon would be updated for {plugin_dir.name}.")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            print(f"Updated Claude icon: {target}")
    return f"./.claude-plugin/icon{suffix}"


# Agent Plugins MCP transport names that Claude Code spells differently
CLAUDE_MCP_TYPES = {"streamable-http": "http"}


def build_claude_mcp(agent_mcp: dict[str, Any]) -> dict[str, Any]:
    """
    Derive Claude's .mcp.json from the Agent Plugins mcp.json:
    drop the agent-plugins.org "$schema" and vendor "extensions" (e.g. OpenAI),
    keep only the "mcpServers" map Claude Code reads.
    """
    servers: dict[str, Any] = {}
    for server_name, server in (agent_mcp.get("mcpServers") or {}).items():
        server = {key: value for key, value in server.items()
                  if key != "extensions"}
        if server.get("type") in CLAUDE_MCP_TYPES:
            server["type"] = CLAUDE_MCP_TYPES[server["type"]]
        servers[server_name] = server
    return {"mcpServers": servers}


def sync_claude_mcp(plugin_dir: Path, check: bool) -> bool:
    """Return True when .mcp.json is (or would be) out of sync."""
    agent_mcp_path = plugin_dir / "mcp.json"
    claude_mcp_path = plugin_dir / ".mcp.json"
    if not agent_mcp_path.exists():
        return False

    expected = build_claude_mcp(load_json(agent_mcp_path))
    current = load_json(claude_mcp_path) if claude_mcp_path.exists() else None
    if current == expected:
        print(f"Claude .mcp.json already in sync for {plugin_dir.name}.")
        return False
    if check:
        print(f"Claude .mcp.json would be updated for {plugin_dir.name}.")
        return True

    claude_mcp_path.write_text(
        json.dumps(expected, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Updated Claude MCP config: {claude_mcp_path}")
    return False


def detect_extra_fields(claude_data: dict[str, Any]) -> list[str]:
    extra = []
    for key in claude_data:
        if key not in CLAUDE_MANIFEST_KEYS and key.lower() not in {k.lower() for k in CLAUDE_MANIFEST_KEYS}:
            extra.append(key)
    return extra


def merge_values(base: dict[str, Any], updates: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    changes: list[str] = []
    result = dict(base)

    for key, value in updates.items():
        if key == "author":
            current = result.get("author")
            if not isinstance(current, dict):
                result[key] = value
                changes.append(key)
                continue

            target_author = dict(current)
            if value.get("name") and target_author.get("name") != value.get("name"):
                target_author["name"] = value["name"]
                changes.append("author.name")
            if value.get("url") and target_author.get("url") != value["url"]:
                target_author["url"] = value["url"]
                changes.append("author.url")
            if value.get("email") and target_author.get("email") != value["email"]:
                target_author["email"] = value["email"]
                changes.append("author.email")
            result[key] = target_author
            continue

        if key not in result or result[key] != value:
            result[key] = value
            changes.append(key)

    return result, changes


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Synchronize Claude plugin metadata from the Agent Plugin manifest, using "
            "the com.openai interface as the source of truth for public metadata."
        )
    )
    parser.add_argument(
        "--plugin-path",
        type=Path,
        default=Path("plugins"),
        help="Plugin directory or plugins root to synchronize.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate whether the Claude manifests match the source and exit 1 if any would change.",
    )
    args = parser.parse_args()

    plugin_dirs = iter_plugin_dirs(args.plugin_path)
    failed = False

    for plugin_dir in plugin_dirs:
        agent_path = plugin_dir / "plugin.json"
        claude_path = plugin_dir / ".claude-plugin" / "plugin.json"

        if not agent_path.exists():
            raise FileNotFoundError(
                f"Agent plugin manifest not found: {agent_path}")

        agent_data = load_json(agent_path)
        expected_updates = build_sync_map(agent_data)
        icon = sync_claude_icon(plugin_dir, agent_data, args.check)
        if icon:
            expected_updates["icon"] = icon

        if not claude_path.exists():
            if args.check:
                print(f"Claude manifest is missing: {claude_path}")
                failed = True
                continue
            claude_data: dict[str, Any] = {"name": plugin_dir.name}
        else:
            claude_data = load_json(claude_path)

        if sync_claude_mcp(plugin_dir, args.check):
            failed = True

        merged, changes = merge_values(claude_data, expected_updates)
        extra_fields = detect_extra_fields(claude_data)

        if args.check:
            mismatches = []
            for key, expected_value in expected_updates.items():
                current_value = claude_data.get(key)
                if current_value != expected_value:
                    mismatches.append(
                        f"{key}: expected {expected_value!r}, found {current_value!r}")

            if extra_fields:
                mismatches.extend(
                    f"extra-field: {field}" for field in extra_fields)

            if not mismatches:
                print(
                    f"Claude manifest is already synchronized for {plugin_dir.name}.")
                continue

            print(f"Claude manifest would be updated for {plugin_dir.name}:")
            for item in mismatches:
                print(f"  - {item}")
            failed = True
            continue

        if changes or extra_fields:
            claude_path.parent.mkdir(parents=True, exist_ok=True)
            claude_path.write_text(
                json.dumps(merged, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            print(f"Updated Claude manifest: {claude_path}")
            for change in changes:
                print(f"  - {change}")
            for field in extra_fields:
                print(f"  - extra-field: {field}")
        else:
            print(f"Claude manifest already in sync for {plugin_dir.name}.")

    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # pragma: no cover - CLI safety net
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
