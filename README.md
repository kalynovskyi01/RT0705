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
Navigateur ── HTTPS :443 ──> srv1 — Nginx
                                 ├── /          ──> Web Flask/Gunicorn :5000
                                 ├── /api/users/ ──> HTTPS :5002 ──> srv3 — Nginx
                                 │                                      └── API Users :5000 ──> MongoDB
                                 └── /api/       ──> HTTPS :5001 ──> srv2 — Nginx
                                                                        └── API Movies :5000 ──> MongoDB

Web Flask ── HTTPS :5001 ──> srv2 — Nginx ──> API Movies :5000
          └─ HTTPS :5002 ──> srv3 — Nginx ──> API Users :5000
```

| Serveur | Adresse privée | Responsabilité | Port publié |
|---|---|---|---:|
| srv1 | `10.11.7.131` | Nginx et interface Web | `443` |
| srv2 | `10.11.7.132` | Nginx HTTPS, API Films/Séries et base MongoDB | `5001` |
| srv3 | `10.11.7.133` | Nginx HTTPS, API Utilisateurs et base MongoDB | `5002` |

**Interface Web et reverse proxy (srv1).** Nginx reçoit les connexions HTTPS
sur le port `443`. Il transmet `/` à l'application Flask, exécutée par Gunicorn
sur le réseau Docker interne, `/api/users/` à l'API Utilisateurs et les autres
chemins `/api/` à l'API Films/Séries.

**API Films/Séries (srv2).** Cette API récupère les informations de TMDB et
fournit les routes de consultation, de recherche et de détail. Nginx reçoit
les requêtes HTTPS sur le port hôte `5001` et les transmet au conteneur Flask
sur le port interne `5000`. L'API utilise sa base MongoDB locale.

**API Utilisateurs (srv3).** Cette API gère les comptes et les
favoris. Nginx reçoit les requêtes HTTPS sur le port hôte `5002` et les
transmet au conteneur Flask sur le port interne `5000`. L'API utilise une base
MongoDB distincte.

Chaque Nginx (Web et APIs) monte un certificat auto-signé contenant l'adresse
IP du serveur comme Subject Alternative Name. OpenSSL doit être installé sur les
hôtes. Générer chaque certificat une seule fois sur son serveur avec
`sh generate-api-certs.sh web` sur srv1,
`sh generate-api-certs.sh movies` sur srv2 et
`sh generate-api-certs.sh users` sur srv3. Le script ne génère que le
certificat demandé afin que chaque clé privée reste sur son serveur. Les
fichiers restent dans les dossiers `nginx/certs` de chaque service, ignorés par
Git. Sur srv1, copier uniquement les certificats publics dans
`web_service/api-certs/` et les concaténer dans `api-ca-bundle.crt` afin que le
service Web puisse vérifier TLS. Les APIs sont accessibles directement via
`https://10.11.7.132:5001/api/...` et
`https://10.11.7.133:5002/api/...`, ou via `https://10.11.7.131/api/...` à
travers le Nginx Web. Les appels API du service Web vont directement de srv1
vers srv2 et srv3 en HTTPS.

Les services Flask communiquent avec leurs bases par le réseau docker, avec
les noms `db_movies` et `db_users` et le port MongoDB interne `27017`. Les
ports MongoDB publiés sur les hôtes sont liés à `127.0.0.1`.

## Déploiement

Les trois fichiers Compose sont indépendants. Sur chaque serveur, le dépôt et
le fichier d'environnement correspondant sont nécessaires.

```bash
# srv2 — depuis la racine du dépôt sur srv2
sh generate-api-certs.sh movies
cd movies_service
docker compose up -d --build

# srv3 — depuis la racine du dépôt sur srv3
sh generate-api-certs.sh users
cd users_service
docker compose up -d --build

# srv1 — depuis la racine du dépôt; remplacer "user" par le compte SSH
sh generate-api-certs.sh web
mkdir -p web_service/api-certs
scp user@10.11.7.132:~/RT0705/movies_service/nginx/certs/server.crt web_service/api-certs/movies-api.crt
scp user@10.11.7.133:~/RT0705/users_service/nginx/certs/server.crt web_service/api-certs/users-api.crt
cat web_service/api-certs/movies-api.crt web_service/api-certs/users-api.crt > web_service/api-certs/api-ca-bundle.crt
cd web_service
docker compose up -d --build --force-recreate
```

Les exemples de variables d'environnement sont présentés dans
[Modelisation/value.md](./Modelisation/value.md). Ils documentent les
paramètres attendus sans publier de secrets réels.

## Sécurité

- Le trafic entre le navigateur et srv1 est chiffré par HTTPS. Le certificat
  utilisé est auto-signé et correspond à l'adresse `10.11.7.131`.
- Les Nginx des APIs utilisent aussi des certificats auto-signés. Le trafic
  du service Web vers srv2/srv3 est chiffré et vérifié avec les certificats
  publics copiés sur srv1. Le reverse proxy Nginx de srv1 ne valide pas les
  certificats des upstreams API. Pour les clients directs, les certificats
  auto-signés ne sont pas approuvés par une autorité de certification et le
  navigateur affiche un avertissement.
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
