# List the available commands (also the default when you run `just`).
list:
    @just --list

# *** Create skills

# Split the LangChain recap into numbered Markdown slides.
# For instance data/langchain-recap-5mn.md
# @see https://just.systems/man/en/recipe-parameters.html
split-slides slidev_file:
    python3 scripts/split_slides.py {{slidev_file}}


# Detect cross-references between skills and draw one PNG graph per plugin (requires Graphviz).
# Also warns about unknown skills, skills from another plugin and names written without backticks.
skills-graph output_dir='dist':
    python3 scripts/skills_graph.py --plugin-path "plugins" --output-dir "{{output_dir}}"

# *** CLAUDE

# Validate the plugin manifest and components with Claude Code.
validate-claude:
    claude plugin validate .
    for plugin_dir in plugins/*; do [ -d "$plugin_dir" ] || continue; plugin_name=$(basename "$plugin_dir"); claude plugin validate "$plugin_dir"; done

# Load a plugin in a Claude Code session.
launch-claude plugin_name='formation-langchain':
    claude --plugin-dir "plugins/{{plugin_name}}"

# Synchronize the Claude manifests from the Agent Plugin manifests.
# The root plugin.json stays authoritative; the Claude `name` remains separate.
# Also derives .mcp.json (Claude) from mcp.json (Agent Plugins).
sync-claude:
    python3 scripts/sync_claude_plugin.py --plugin-path "plugins"

# Regenerate the Git-tracked .dist-claude-tracked/ folder submitted to the Claude directory
# (only the file types it accepts from non-Verified organizations). Commit the result.
update-claude-tracked: sync-claude
    python3 scripts/export_claude_plugin.py --plugin-path "plugins" --output-dir ".dist-claude-tracked"

# Push each committed .dist-claude-tracked/<plugin>/ to its own branch claude/<plugin>, to submit to the Claude directory.
publish-claude-branch remote='origin':
    python3 scripts/publish_claude_branches.py --remote "{{remote}}"

# *** AGENT PLUGINS

# Validate the com.openai interface and other extensions metadata 
# against its JSON schema file for every plugin.
validate-openai-interface:
    python3 scripts/validate_agent_plugin_extensions.py --plugin-path "plugins"

# *** Build

# Regenerate both marketplace plugin lists from the plugin manifests.
update-marketplaces:
    python3 scripts/update_marketplaces.py


# uv tool install git+https://github.com/NVIDIA/skillspector.git
# /!\ Will use OPENAI_API_KEY, it ain't free
audit-security:
    uv run skillspector scan ./plugins



# Package every plugin as a ZIP archive for direct installation or GitHub release assets.
# Also creates a "-claude" ZIP restricted to the file types accepted by the Claude directory.
# Example: just zip
zip:
    for plugin_dir in plugins/*; do [ -d "$plugin_dir" ] || continue; plugin_name=$(basename "$plugin_dir"); python3 scripts/package_plugin.py --plugin-path "$plugin_dir" --output "dist/$plugin_name.zip"; python3 scripts/package_plugin.py --plugin-path "$plugin_dir" --output "dist/$plugin_name-claude.zip" --claude; done

# *** Publish

# Bump every plugin version in both manifests and create the matching Git tag.
# Example: just bump-version patch
bump-version bump='patch':
    # Bump every plugin manifest to the same project version, then commit and tag once.
    new_version=$(python3 scripts/bump_version.py --plugin-path "plugins" --part "{{bump}}" ); git add -A ; git commit -am "Bump version to $new_version" ; git tag -a "v$new_version" -m "Release v$new_version"; git push --tags;



# *** MCP SERVERS (one FastMCP project per plugin in mcp-servers/, see mcp-servers/README.md)

# Run the tests of every MCP server.
mcp-test:
    for server_dir in mcp-servers/*/; do [ -f "$server_dir/pyproject.toml" ] || continue; echo "== $server_dir"; (cd "$server_dir" && uv run pytest -q) || exit 1; done

# Start an MCP server locally on http://localhost:8000/mcp
mcp-dev server='formation-langchain':
    cd "mcp-servers/{{server}}" && uv run uvicorn app:app --reload --port 8000

# Open the MCP Inspector against the local server (run `just mcp-dev` first).
mcp-inspect server='formation-langchain':
    npx @modelcontextprotocol/inspector --transport http --server-url http://localhost:8000/mcp

# Deploy an MCP server to its own Vercel project (run `vercel link` once in its folder).
mcp-deploy server='formation-langchain':
    cd "mcp-servers/{{server}}" && vercel deploy --prod
