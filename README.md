# Formations AI-learning pour l'IA agentique - par LBKE

L'AI-learning consiste à utiliser un assistant IA pour se former à un nouveau domaine et acquérir des compétences professionnelles. Pour cela, il faut installer des "skills" qui transforment votre IA préférée en véritable formateur. LBKE est le premier organisme de formation présent sur les places de marché de plugins IA, avec son plugin de skills "Formation LangChain LBKE".

Le dépôt propose deux plugins complémentaires : `formation-langchain`, centré sur l'apprentissage de LangChain et LangGraph, et `formation-ia-agentique`, un point d'entrée pour découvrir les concepts de l'IA agentique et choisir un parcours.

Le plugin `formation-langchain` accompagne l'utilisateur de la préparation de l'environnement Python à la création d'un agent ou d'un graphe LangGraph, puis au déploiement. Le plugin `formation-ia-agentique` aide à démarrer une formation et oriente vers le parcours technique LangChain si nécessaire. Les skills internes de création et de maintenance sont conservées dans `.agents/skills/`, séparément des skills distribuées avec les plugins.

Pour allez plus loin dans votre formation, découvrez le catalogue de [formations courtes à l'IA agentique de LBKE](https://www.lbke.fr/formations).

Le fichier `AGENTS.md` explique le fonctionnement de la base de code, pour les humains et pour l'IA.

## Test rapide - formation LangChain

Découvrez le plugin `formation-langchain` en installant la skill de démarrage avec l'outil [skills par Vercel](https://github.com/vercel-labs/skills) : 

```sh
npx skills add https://github.com/lbke/agent-plugins-formation-ia-agentique/tree/main/plugins/formation-langchain/skills/demarrer-formation-langchain
```

## Installation des plugins

### Plugin "Formation LangChain LBKE" pour ChatGPT

Le plugin `Formation LangChain LBKE` est disponible [sur la place de marché de plugins officielle de ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6b10809b96a481918f47e4485b98546a) pour une installation en un clic.

### Applications de bureau Claude, ChatGPT, Goose - installation via le fichier zip 

Le projet respecte le standard Agent Plugins, les skills sont donc installables dans [tous les clients compatibles](https://agent-plugins.org/compatible-clients).

Vous trouverez la dernière version zippée de l'application dans [l'onglet release du dépôt GitHub](https://github.com/lbke/agent-plugins-formation-ia-agentique/releases).

Téléchargez la version zippée du plugin et installez-la dans votre plateforme IA favorite. Pour Claude, préférez l'archive suffixée `-claude.zip` : elle ne contient que les types de fichiers acceptés par Claude (sans scripts Python ni SVG).

### Claude Code via les sources

Clonez le dépôt.

Le dépôt fournit la marketplace Claude **Formations LBKE** dans `.claude-plugin/marketplace.json`. Ajoutez-la avec `claude plugin marketplace add .`

Puis installez le plugin avec `claude plugin install formation-langchain@lbke-formations` ou `claude plugin install formation-ia-agentique@lbke-formations`. Pour charger directement le plugin LangChain pendant son développement, utilisez `just launch-claude` (ou `claude --plugin-dir plugins/formation-langchain`). Pour lancer l'autre plugin, utilisez `just launch-claude formation-ia-agentique`.

### ChatGPT, VS Code, Mistral Vibe (Agent Plugins) via les sources

Les plugins `plugins/formation-langchain/` et `plugins/formation-ia-agentique/` contiennent chacun leurs manifestes Agent Plugins ainsi que leurs skills. Une marketplace locale est définie `.agents/plugins/marketplace.json`.


Chaque plugin fournit des skills et déclare un serveur MCP distant hébergé par LBKE (voir la section « Données »). La marketplace locale permet de le tester ou de le distribuer dans un dépôt ; elle ne publie pas le plugin dans le répertoire public de ChatGPT.

Les deux marketplaces référencent le plugin sous `plugins/`, ce qui permet d'en ajouter d'autres sans modifier leur structure.

Dans l'application de bureau ChatGPT, ouvrez le dépôt comme projet local de confiance, puis redémarrez l'application pour faire apparaître la marketplace **Formations LBKE** dans le répertoire des plugins. Vous pourrez alors installer **Formation LangChain** et **Formation IA agentique**.

Pour les autres outils, notamment ceux en ligne de commandes, consultez la documentation appropriée (exemple avec [l'agent open source goose](https://goose-docs.ai/docs/guides/context-engineering/plugins) ou [Mistral Vibe](https://docs.mistral.ai/vibe/code/cli/plugins)).

### GitHub Copilot - en ligne de commande

GitHub Copilot ne propose pas de marketplace unifiée à ce jour, il faut donc d'abord configurer la marketplace `lbke-formations` via GitHub, puis installer chaque plugin proposé par LBKE. Quelques commandes suffisent.

```sh
# Installer la marketplace
copilot plugin marketplace add lbke/agent-plugins-formation-ia-agentique
copilot plugin marketplace browse lbke-formations
# Installer les plugins
copilot plugin install formation-langchain@lbke-formations
copilot plugin install ia-agentique@lbke-formations
# Etc. pour chaque plugin
```

[Documentation de l'installation de plugins pour GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing) ([documentation équivalente pour VS Code via Copilot](https://code.visualstudio.com/docs/agent-customization/agent-plugins))

### Bonne pratique : menez un audit de sécurité

Installer des skills depuis un dépôt GitHub n'est pas toujours recommandé : vous pouvez procéder vous-mêmes à une analyse de sécurité avec l'outil [SkillSpector](https://github.com/NVIDIA/SkillSpector) de NVidia.

## Données

Les skills fonctionnent sans connecteur : leur contenu est lu localement par votre assistant. En revanche, chaque plugin déclare un **serveur MCP distant hébergé par LBKE** (fichier `mcp.json`, ou `.mcp.json` pour Claude), qui reçoit des données lorsque l'assistant appelle l'un de ses outils :

| Plugin | Serveur MCP | Hébergement |
| --- | --- | --- |
| `formation-langchain` | `https://agent-plugins-formation-langchain-mcp.lbke.fr/mcp` | Vercel |
| `formation-ia-agentique` | `https://agent-plugins-mcp-server.lbke.fr/mcp` | Vercel |

Données envoyées : uniquement les paramètres des appels d'outils, choisis par l'assistant à partir de la conversation. Pour le serveur `formation-langchain`, il s'agit de codes prédéfinis (identifiants des critères de compétences validés, profil de l'apprenant parmi une liste fermée), sans texte libre. Les serveurs fonctionnent sans état et n'enregistrent pas ces données dans une base ; l'hébergeur peut conserver des journaux techniques des requêtes (adresse IP, date, URL). Aucune authentification n'est requise et aucune donnée de compte n'est collectée. Voir aussi la [politique de confidentialité](https://skills.lbke.fr/confidentialite).

Les messages que vous adressez à votre assistant (Claude, ChatGPT…) sont traités par celui-ci selon les conditions et paramètres de confidentialité applicables à votre compte.

## Commandes

Installez [just](https://github.com/casey/just), puis lancez `just` pour afficher les commandes courantes. Utilisez `just validate-claude` pour vérifier la marketplace et ses plugins Claude, `just launch-claude` pour charger le plugin LangChain dans Claude Code, `just zip` pour générer dans `dist/` les archives ZIP installables (dont une variante `-claude.zip` par plugin), `just split-slides data/langchain-recap-5mn.md` pour extraire les diapositives numérotées, ou `just skills-graph` pour générer dans `dist/` un graphe des références entre skills par plugin (nécessite Graphviz) (et signaler les noms de skills inconnus ou écrits sans backticks). Le workflow de release génère les archives des deux plugins.

## Contributions

Dépôt GitHub : https://github.com/lbke/agent-plugins-formation-ia-agentique

Voir la skill `poser-une-question-a-un-formateur-ia` pour transmettre une question ou suggestion d'amélioration aux formateurs IA agentique de LBKE, via un ticket GitHub.

Ce dépôt constitue aussi un exemple de base de code pour développer des plugins IA multi-plateformes.

## Roadmap

### Projet

- Publier le dépôt sur les marketplaces MCP.

### Concepts

- MCP
- RAG
- Mastra (JavaScript)
- Fondamentaux de l'agentique

### Structuration sous forme de framework

- Schéma JSON avec les extensions Agent Plugin
- Gestion efficace multi-plugins : build global, build par plugin optionnel, définir une politique de versionnage (même version pour tous les plugins pour le moment)
- Templates jinja pour a réutilisation de blocs de prompts, étape de compilation, différenciation des skills internes (génération de skills à partir de support de formation) et publiées dans le plugin.

## Réferences

### Standards pour la structure des plugins et des skills

- [Agent Plugins](https://agent-plugins.org/) pour ChatGPT, VS Code, Cursor...
- [Agent Skills](https://agentskills.io/home)

## Documentation technique

- Claude : [documentation](https://code.claude.com/docs/en/plugins/overview), [reference plugin.json](https://code.claude.com/docs/en/plugins/manifest-reference)
- VSCode : [documentation Agent Plugin](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference)
- GitHub Copilot: [installation et gestion des marketplace](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing), [créer une marketplace et l'installer](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-marketplace) (format identique à Claude Code), [créer un plugin (format agent plugin)](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating) 
- Goose : [Agent skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills/), [plugins](https://goose-docs.ai/docs/guides/context-engineering/plugins), [abandon du support d'un registre spécifique](https://github.com/aaif-goose/goose/discussions/10830), [making goose marketplace install easier](https://github.com/aaif-goose/goose/issues/13150)

## Interfaces de publication de plugins

- [Publication pour Claude](https://claude.ai/directory/manage)
- [Publication pour OpenAI](https://platform.openai.com/plugins) (bouton "upload") et [Documentation pour OpenAI](https://developers.openai.com/plugins/deploy/submission), [guidelines des plugins](https://developers.openai.com/plugins/plugin-guidelines)

## Marketplaces de plugins

- [Cursor marketplace](https://cursor.com/marketplace)
- [Registre officiel MCP](https://github.com/modelcontextprotocol/registry)
- [Skill.sh](https://www.skills.sh/docs/faq) : leaderboard géré par Vercel et rempli automatiquement lors du téléchargement de skills via [`npx skill ass`](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) (ne gère pas les plugins), le fichier [skill.sh.json](https://www.skills.sh/docs/customize) permet de gérer la page d'accueil affichée sur le site
