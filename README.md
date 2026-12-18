# Formation LangChain LBKE

Apprendre à concevoir des applications et des agents avec LangChain et LangGraph grâce à des explications progressives et des exercices guidés, par LBKE, organisme de formation.

Commencez par la skill `demarrer-formation-langchain` : elle vérifie votre point de départ et vous oriente vers les autres skills (prérequis, environnement, premier projet, agent, graphe LangGraph, déploiement).

## Installation

Dans Claude Code : `/plugin install formation-langchain --marketplace lbke/agent-plugins-formation-ia-agentique`. Pour les autres clients, voir https://github.com/lbke/agent-plugins-formation-ia-agentique.

## Données

Les skills fonctionnent sans connecteur. Le plugin déclare en revanche un serveur MCP distant hébergé par LBKE sur Vercel : `https://agent-plugins-formation-langchain-mcp.lbke.fr/mcp`. Lorsque l'assistant appelle l'un de ses outils (évaluation des compétences, recommandation de parcours), il envoie à ce serveur les paramètres de l'appel : des codes prédéfinis (identifiants des critères de compétences validés, profil de l'apprenant parmi une liste fermée), sans texte libre. Le serveur fonctionne sans état et n'enregistre pas ces données ; l'hébergeur peut conserver des journaux techniques des requêtes (adresse IP, date, URL). Aucune authentification, aucune donnée de compte.

Politique de confidentialité : https://skills.lbke.fr/confidentialite. Vos messages sont traités par votre assistant selon les conditions de votre compte.

Source, tickets et documentation : https://github.com/lbke/agent-plugins-formation-ia-agentique (licence MIT, LBKE).
