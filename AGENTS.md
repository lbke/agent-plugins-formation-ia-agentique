# Instructions for coding agents

## Internal skills

This repository keeps its internal, reusable development skills in `.agents/skills/`. Before working on plugin content or repository structure, read the relevant internal skill there; in particular, use `creer-skills-depuis-supports` when authoring user-facing skills and `maintenir-ce-depot` for repository conventions.

Internal skills under `.agents/skills/` guide development and are not part of a published plugin. Published skills live under `plugins/<plugin-name>/skills/` and are packaged for end users. Keep these two sets separate: only put learning experiences intended for plugin users in a plugin's `skills/` directory.

Note that `.agents/plugins/marketplace.json` is a published file; it documents the list of published plugins in this repository.

### References - support of local .agents/skills (for developing this codebase)

- [Cursor supports.agents/skills](https://cursor.com/docs/skills#skill-directories)
- [GitHub Copilot supports .agents/skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)

## Structure

This repository is a bundle of Claude and Agent Plugin packages, not a traditional application. Its main content consists of skills, manifests, training materials, and small helper scripts.

## Organisation

- `plugins/<plugin-name>/skills/<skill-name>/SKILL.md`: published skills distributed to users.
- `plugins/<plugin-name>/plugin.json`: Agent Plugins manifest.
- `plugins/<plugin-name>/.claude-plugin/plugin.json`: Claude manifest.
- `.claude-plugin/marketplace.json`: Claude Code marketplace.
- `.agents/plugins/marketplace.json`: Agent Plugins marketplace.
- `.agents/skills/`: internal skills that guide development agents. They are not part of a plugin and are not published.
- `.dist-claude-tracked/<plugin-name>/`: generated, Git-tracked copy of each plugin restricted to the file types accepted by the Claude directory (see "Claude" below). Do not edit by hand.
- `data/`: source material and presentations used to produce and organize the training content.
- `scripts/`: small helper scripts directly related to the content.
- `mcp-servers/<plugin-name>/`: one self-contained FastMCP (Python) server per plugin, each deployed as its own Vercel project. See `mcp-servers/README.md`.

Do not confuse internal skills with published ones: a skill for creating skills or maintenance instructions is internal and belongs in `.agents/skills/`. A learning skill intended for learners belongs in `plugins/<plugin-name>/skills/` and will be included in the plugin.

## Conventions for structuring skills files

- Keep user-facing learning content in the plugin `skills/` folder.
- Keep development skills in `.agents/skills/`; general instructions for the repository root belong in `AGENTS.md`.
- For a published skill, follow the expected format: frontmatter `name` and `description` in `SKILL.md`, in the language of the training support.
- Put references in the `references/` folder.
- When a published skill is added or removed, update the README.
- Keep helper scripts minimal, without hidden dependencies, and directly tied to the use case.

## Skill content conventions (for skills in the plugins)

- Write in French (important!)
- The user is designated as "l'apprenant" or "l'utilisateur" and never "l'étudiant".
- These plugins are about teaching and not automating programming of agentic AI apps: skills shoud include references to the doc, explanations, ouverture on how to keep progressing, examples, use case ideas.
- Prefer targeted skills, each representing a concrete use case. Favour using multiple small skills together rather than big skills.
- Keep every useful link (official documentation, LBKE guides and resources, templates) in a `references/` file inside the skill, and point to that file from `SKILL.md` rather than scattering URLs in the body.
- When a skill is modified (renamed, moved, or its content/scope changed), search the repository for its name to find every place it is referenced (README, other skills, manifests, `data/`, scripts) and check that each mention is still accurate after the change.
- Consult the current source documentation rather than reproducing outdated APIs or guarantees from older examples. Add current docs as reference if they are official : coming from LangChain docs, LangChain website, or LBKE.
- Do not add generic server code or infrastructure unless the training content requires it.

## Claude

Claude respects the Agent Skill format standard, but uses its own structure for "plugin.json". The Agent Plugins plugin.json is the source of truth for common fields, which are then replicated in Claude plugin.json through an helper script `sync_claude_plugin`.

The same script (`just sync-claude`) derives `.mcp.json` (read by Claude Code) from the Agent Plugins `mcp.json`: it keeps only `mcpServers`, drops `$schema` and vendor `extensions` (e.g. OpenAI fields), and renames the `streamable-http` transport to Claude's `http`. Never edit `.mcp.json` by hand; edit `mcp.json` and re-run the sync.

Claude field names use `Url` (`supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl`, `documentationUrl`) while the OpenAI interface uses `URL` (`supportURL`, `privacyPolicyURL`...), and Claude's `icon` comes from OpenAI's `logo`: the sync copies that image to `.claude-plugin/icon.png` (or `icon.jpg`) and sets `icon` to that path, as the directory requires the icon there. Warnings `UNKNOWN_KEY` / `UNKNOWN_KEY_CROSS_TOOL` on these listing fields (including `icon`) need no action. The Claude directory review warns that Claude Code ignores these URL fields at load time: this is expected ("No action needed"), they are listing fields read by the directory, so keep them.

### Claude directory: listing must disclose data sent

The directory compares the listing (README "Données" sections, submission form, privacy policy) with what the plugin sends. Both plugins ship a remote MCP server (`mcp.json`), so never write that the plugin has no connector or sends no data: the submission bounces with "Listing says local-only, the plugin sends data" (`DP_TAG_BOUNCE`). Keep the "Données" sections of the root `README.md` and of each `plugins/<plugin>/README.md` (the one the directory reads on `claude/<plugin>`) in sync with `mcp.json`.

### Claude directory: restricted file types

The Claude plugin directory refuses files outside an allowed list from organizations that are not "Verified" (error `LOCAL_CODE_FILE_TYPE`). Only Markdown, text, JSON, YAML and PNG/JPEG/GIF/WebP/ICO images are accepted: no `.py` scripts, no `.svg` (unless a strictly drawing-only SVG under 256 KiB), no package manager or build files, no `CLAUDE.md`/`AGENTS.md`. It also warns that a root `plugin.json` (Agent Plugins format) is ignored, since Claude only reads `.claude-plugin/plugin.json`.

Therefore `just zip` produces, for each plugin, a `dist/<plugin>-claude.zip` (via `package_plugin.py --claude`) that keeps only the accepted file types and leaves out the Agent Plugins `plugin.json` and `mcp.json`. Use this archive for a direct install in Claude apps; the directory itself is submitted from a Git folder (see below). Skills relying on a helper script (e.g. `configurer-cles-api-langchain/scripts/check_env.py`) lose it in the Claude archive and folder, so their `SKILL.md` must stay usable without it.

### Claude directory: Git-tracked `.dist-claude-tracked/` folder

The Claude directory is fed from the GitHub repository (a folder on a branch), not from a ZIP. It refuses any submission of `plugins/<plugin>/` with:

> Directory policy refused this version. Reason: File outside the allowed list accepted only from Verified organizations.

As of 2026/12, Anthropic does not document how to become a "Verified organization", so we cannot rely on it. Instead, `just update-claude-tracked` runs `sync-claude` then `scripts/export_claude_plugin.py`, which regenerates `.dist-claude-tracked/<plugin>/` with the same filter as the `-claude.zip` archives. This folder is committed to Git.

The directory scans the whole tree of the submitted branch, so submitting `.dist-claude-tracked/<plugin>` on `main` is still refused (`main` contains `.py` files etc.). Therefore `just publish-claude-branch` (run from `main`) uses `git subtree split` to push each `.dist-claude-tracked/<plugin>/` to its own branch `claude/<plugin>` (one plugin per branch, plugin at the branch root, nothing else). Submit that branch (e.g. `claude/formation-langchain`) to the Claude directory.

- Never edit `.dist-claude-tracked/` by hand; edit `plugins/` and re-run the command.
- Never commit on `claude/*` branches: they are generated, read-only outputs (protect them on GitHub). The split is deterministic, so each publication is a fast-forward push.
- Before each Claude directory submission (typically after `just bump-version`): `just update-claude-tracked`, commit, then `just publish-claude-branch`, otherwise the directory will publish a stale version. The recipe refuses to run if `.dist-claude-tracked/` has uncommitted changes.
- `.claude-plugin/marketplace.json` still points to `plugins/`: Claude Code users installing from the marketplace get the full plugin, helper scripts included.

## OpenAI

As of 2026/10, OpenAI doesn't accept skills-only plugins anymore.

"Use only letters, numbers, underscores, or hyphens, starting with a letter or number.": this is in regards to the plugin name, it can't be "fr.lbke.plugin-name" for OpenAI (though Agent Plugins standard accepts it) as dots are forbidden.

For an MCP server: the MCP servers now live in `mcp-servers/` (FastMCP). Each server should have a `public/.well-known/openai-apps-challenge` file (text file but without any extension) with a value provided in OpenAI interface. Vercel serves `public/` at the domain root, `vercel.json` sets its `text/plain` Content-Type, and a FastMCP route serves the same file outside Vercel. The legacy Skybridge server (separate repository) used the same file.

NOTE: some build system may alter the final path and add a prefix, this will mess up the `.well-known` discovery. See this issue regarding to how Skybridge handles the public folder: https://github.com/alpic-ai/skybridge/issues/1142

To record the demo video (an automated approach is described in the internal skill `.agents/skills/enregistrer-video-chatgpt`): loads the plugin in ChatGPT interface, desktop app is needed for a plugin with MCP : https://chatgpt.com/plugins. Run each positive test case in the video. 
We hosted a quick demo in the MCP server directly using [Skybridge /public folder](https://docs.skybridge.tech/guides/assets-and-styling) (final URL will be `/assets/<file-path>). 
But using any kind of static file host should work (domain doesn't have to be the official company domain).

Recommended for new videos: a [Cloudflare R2 public bucket](https://developers.cloudflare.com/r2/buckets/public-buckets/) (public development URL `r2.dev` or a custom domain). This keeps large video files out of git and out of the Vercel bundle of the FastMCP servers. Put the public video URL in `extensions.com.openai.review.demo_recording_url` of the plugin's `plugin.json`.

## GitHub Copilot

GitHub Copilot reuses the Claude Code marketplace location ([according to this doc](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-marketplace)).

## Goose

Does only support plugin install, not marketplace yet: https://goose-docs.ai/docs/guides/context-engineering/plugins

## Project management scripts

The repository uses `just` as its task runner. It does not have a JavaScript/TypeScript build pipeline or a dedicated test suite; validation mainly concerns the plugins, content, and relevant scripts.

- `just --list`: list available commands.

Internal skills must not be copied into archives or plugin skill folders.

`just` commands may call Python scripts in the `scripts/` directory.

Prefer orchestration in `just` (for example, running a loop across all plugins) and core Python functions for transformations (such as editing JSON).

Keep the `justfile` lean: a recipe is one or two command lines. Any logic beyond that (checks, conditions, multi-step git operations, inline bash scripts) belongs in a separate script under `scripts/` that the recipe calls.

Doc: https://github.com/casey/just

Use the scripts to audit the project : validate plugin file, run a security audit with SkillSpector...

## Skills over MCP

Skills served directly from the MCP server is an extension of the MCP protocol.

For now, we stick to defining skills as file structured in a plugin, and providing a separate MCP server.

The advantage is that the zip of skills can be exported easily without carrying a complete client/server architecture with MCP.

References:

- https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2640
- https://docs.skybridge.tech/guides/skills
