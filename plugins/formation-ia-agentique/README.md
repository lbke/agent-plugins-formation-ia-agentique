# Formation IA agentique

Découvrir les concepts de l'IA agentique et construire un parcours d'apprentissage adapté à ses objectifs, par LBKE, organisme de formation.

Commencez par la skill `demarrer-sa-formation-ia-agentique` : elle oriente le parcours, vérifie les prérequis et mobilise les autres skills du plugin.

## Installation

Dans Claude Code : `/plugin install formation-ia-agentique --marketplace lbke/agent-plugins-formation-ia-agentique`. Pour les autres clients, voir https://github.com/lbke/agent-plugins-formation-ia-agentique.

## Données

Les skills fonctionnent sans connecteur. Le plugin déclare en revanche un serveur MCP distant hébergé par LBKE sur Vercel : `https://agent-plugins-mcp-server.lbke.fr/mcp`. Lorsque l'assistant appelle l'un de ses outils, il envoie à ce serveur les paramètres de l'appel, choisis à partir de la conversation. Le serveur n'enregistre pas ces données dans une base ; l'hébergeur peut conserver des journaux techniques des requêtes (adresse IP, date, URL). Aucune authentification, aucune donnée de compte.

Politique de confidentialité : https://www.lbke.fr/cgv. Vos messages sont traités par votre assistant selon les conditions de votre compte.

Source, tickets et documentation : https://github.com/lbke/agent-plugins-formation-ia-agentique (licence MIT, LBKE).
