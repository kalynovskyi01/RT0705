# RT0705 — Application de vidéothèque

## Présentation

Ce projet consiste en une application Web de consultation de
films et de séries télévisées. Elle s'appuie sur les données fournies par
TMDB et propose également la gestion de favoris.

## Fonctionnalités

- Affichage des films et séries tendance.
- Recherche et consultation des fiches de films et de séries.
- Ajout et suppression de contenus dans une liste personnelle de favoris.

## Architecture microservices

L'application est répartie en trois services Flask, chacun déployé avec
Docker Compose sur un serveur distinct.

```text
Navigateur
    | HTTPS :443
    v
srv1 — Nginx — Web Flask/Gunicorn :5000
                    | HTTP :5001
                    +--------------------> srv2 — API Films/Séries
                    |                               |
                    |                               +--> MongoDB
                    |
                    | HTTP :5002
                    +--------------------> srv3 — API Utilisateurs
                                                    |
                                                    +--> MongoDB
```

| Serveur | Adresse privée | Responsabilité | Port publié |
|---|---|---|---:|
| srv1 | `10.11.7.131` | Nginx et interface Web | `443` |
| srv2 | `10.11.7.132` | API Films/Séries et base MongoDB | `5001` |
| srv3 | `10.11.7.133` | API Utilisateurs et base MongoDB | `5002` |

**Interface Web (srv1).** Nginx reçoit les connexions HTTPS et transmet les
requêtes à l'application Flask, exécutée par Gunicorn sur le réseau Docker
interne.

**API Films/Séries (srv2).** Cette API récupère les informations de TMDB et
fournit les routes de consultation, de recherche et de détail. Elle utilise
sa base MongoDB locale.

**API Utilisateurs (srv3).** Cette API gère les comptes et les
favoris. Elle utilise une base MongoDB distincte.

Les services Flask communiquent avec leurs bases par le réseau docker, avec
les noms `db_movies` et `db_users` et le port MongoDB interne `27017`. Les
ports MongoDB publiés sur les hôtes sont liés à `127.0.0.1`.

## Déploiement

Les trois fichiers Compose sont indépendants. Sur chaque serveur, le dépôt et
le fichier d'environnement correspondant sont nécessaires.

```bash
# srv1 — interface Web et Nginx
cd web_service
docker compose up -d --build

# srv2 — API Films/Séries et MongoDB
cd movies_service
docker compose up -d --build

# srv3 — API Utilisateurs et MongoDB
cd users_service
docker compose up -d --build
```

Les exemples de variables d'environnement sont présentés dans
[Modelisation/value.md](./Modelisation/value.md). Ils documentent les
paramètres attendus sans publier de secrets réels.

## Sécurité

- Le trafic entre le navigateur et srv1 est chiffré par HTTPS. Le certificat
  utilisé est auto-signé et correspond à l'adresse `10.11.7.131`.
- Les échanges entre srv1 et les APIs de srv2 et srv3 utilisent actuellement
  HTTP sur le réseau privé ; ils ne sont donc pas chiffrés.
- Les règles pare-feu prévues pour les trois serveurs sont décrites dans
  [firewall_rules/rules.md](./firewall_rules/rules.md). Elles prévoient de
  limiter l'accès aux APIs à srv1. Leur application dépend de la configuration
  effective des serveurs et de Docker.
- Les scripts `init.js` créent des comptes MongoDB applicatifs avec des rôles
  limités aux collections nécessaires. Les applications reçoivent leurs
  paramètres par des variables d'environnement.
- L'API Utilisateurs vérifie une clé partagée pour les appels internes. Le
  transfert de l'identifiant utilisateur entre services reste une limite de
  l'authentification actuelle.

Le projet est destiné à une démonstration universitaire. Le chiffrement des
communications entre services et le renforcement de l'authentification
constituent des améliorations possibles avant une utilisation en production.
