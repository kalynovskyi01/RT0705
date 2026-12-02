# RT0705 — Application de vidéothèque

## Présentation

Ce projet consiste en une application Web de consultation de
films et de séries télévisées. Elle s'appuie sur les données fournies par
TMDB et propose également la gestion de favoris.

L'infrastructure repose sur une **architecture microservices** : l'application
est découpée en trois services indépendants (interface Web, API Films/Séries,
API Utilisateurs). Chaque service a sa propre responsabilité, son propre
déploiement Docker Compose sur un serveur dédié et, pour les APIs, sa propre
base de données MongoDB. Les services communiquent uniquement par des API REST
en HTTPS.

Toute la partie modélisation (plan réseau, diagrammes UML, configuration des
serveurs, suivi du développement) se trouve dans le dossier
[Modelisation/](./Modelisation/).

## Fonctionnalités

- Affichage des films et séries tendance.
- Recherche et consultation des fiches de films et de séries.
- Ajout et suppression de contenus dans une liste personnelle de favoris.

## Architecture microservices

L'application est répartie en trois services Flask, chacun déployé avec
Docker Compose sur un serveur distinct.

Le plan réseau détaillé (conteneurs, ports publiés, flux et règles pare-feu)
est disponible dans
[Modelisation/Infra/Network](./Modelisation/Infra/Network/) :
[image PNG](<./Modelisation/Infra/Network/network_plan_rt0705.png>) et
[source Excalidraw](./Modelisation/Infra/Network/network_plan_rt0705.excalidraw).

![Plan réseau RT0705](<./Modelisation/Infra/Network/network_plan_rt0705(4).png>)

```text
Navigateur ── HTTPS :443 ──> srv1 — Nginx ──> Web Flask/Gunicorn :5000
                                                ├── HTTPS :5001 ──> srv2 — Nginx ──> API Movies :5000 ──> MongoDB
                                                └── HTTPS :5002 ──> srv3 — Nginx ──> API Users :5000  ──> MongoDB
```

| Serveur | Adresse privée | Responsabilité | Port publié |
|---|---|---|---:|
| srv1 | `10.11.7.131` | Nginx et interface Web | `443` |
| srv2 | `10.11.7.132` | Nginx HTTPS, API Films/Séries et base MongoDB | `5001` |
| srv3 | `10.11.7.133` | Nginx HTTPS, API Utilisateurs et base MongoDB | `5002` |

**Interface Web et reverse proxy (srv1).** Nginx reçoit les connexions HTTPS
sur le port `443` et les transmet à l'application Flask, exécutée par Gunicorn
sur le réseau Docker interne. Le Nginx de srv1 n'expose pas les APIs : seule
l'application Flask, côté serveur, appelle srv2 et srv3.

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
`sh generate-certs.sh web` sur srv1,
`sh generate-certs.sh movies` sur srv2 et
`sh generate-certs.sh users` sur srv3. Le script ne génère que le
certificat demandé afin que chaque clé privée reste sur son serveur. Les
fichiers restent dans les dossiers `nginx/certs` de chaque service, ignorés par
Git. Sur srv1, copier uniquement les certificats publics dans
`web_service/api-certs/` et les concaténer dans `api-ca-bundle.crt` afin que le
service Web puisse vérifier TLS. Les APIs sont accessibles directement via
`https://10.11.7.132:5001/api/...` et
`https://10.11.7.133:5002/api/...`. Les appels API du service Web vont
directement de srv1 vers srv2 et srv3 en HTTPS.

Les services Flask communiquent avec leurs bases par le réseau docker, avec
les noms `db_movies` et `db_users` et le port MongoDB interne `27017`. Les
ports MongoDB publiés sur les hôtes sont liés à `127.0.0.1`.

## Déploiement

Les trois fichiers Compose sont indépendants. Sur chaque serveur, le dépôt et
le fichier d'environnement correspondant sont nécessaires.

```bash
# srv2 — depuis la racine du dépôt sur srv2
sh generate-certs.sh movies
cd movies_service
docker compose up -d --build

# srv3 — depuis la racine du dépôt sur srv3
sh generate-certs.sh users
cd users_service
docker compose up -d --build

# srv1 — depuis la racine du dépôt; remplacer "user" par le compte SSH
sh generate-certs.sh web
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

## Modélisation

Le dossier [Modelisation/](./Modelisation/) regroupe :

| Élément | Emplacement |
|---|---|
| Plan réseau et déploiement Docker | [Infra/Network](./Modelisation/Infra/Network/) |
| Configuration réseau des serveurs (netplan) | [Infra/srv1](./Modelisation/Infra/srv1/), [srv2](./Modelisation/Infra/srv2/), [srv3](./Modelisation/Infra/srv3/) |
| Diagramme de classes | [uml/Diagramme_class](./Modelisation/uml/Diagramme_class/) |
| Diagrammes de séquence (visiteur, utilisateur) | [uml/seque_visiteur](./Modelisation/uml/seque_visiteur/), [uml/seque_user](./Modelisation/uml/seque_user/) |
| Description fonctionnelle | [Modelisation.md](./Modelisation/Modelisation.md) |
| Exemples de fichiers `.env` | [value.md](./Modelisation/value.md) |
| Suivi du développement | [suivi_developpement_movie_website.xlsx](./Modelisation/suivi_developpement_movie_website.xlsx) |

## Sécurité

- Le trafic entre le navigateur et srv1 est chiffré par HTTPS. Le certificat
  utilisé est auto-signé et correspond à l'adresse `10.11.7.131`.
- Les Nginx des APIs utilisent aussi des certificats auto-signés. Le trafic
  du service Web vers srv2/srv3 est chiffré et vérifié avec les certificats
  publics copiés sur srv1. Pour les clients directs, les certificats
  auto-signés ne sont pas approuvés par une autorité de certification et le
  navigateur affiche un avertissement.
- Les règles pare-feu des trois serveurs sont décrites dans
  [firewall_rules/rules.md](./firewall_rules/rules.md). UFW filtre les ports
  de l'hôte (SSH, HTTPS). Comme Docker contourne les règles UFW pour les ports
  publiés, l'accès aux ports `5001` et `5002` est restreint à srv1 par une
  règle dans la chaîne `DOCKER-USER` sur srv2 et srv3.
- Le Nginx de srv1 n'expose que l'interface Web : les APIs ne sont pas
  accessibles à travers srv1.
- Les scripts `init.js` créent des comptes MongoDB applicatifs avec des rôles
  limités aux collections nécessaires. Les applications reçoivent leurs
  paramètres par des variables d'environnement.
- L'API Utilisateurs vérifie une clé partagée pour les appels internes. Le
  transfert de l'identifiant utilisateur entre services reste une limite de
  l'authentification actuelle.

Le projet est destiné à une démonstration universitaire. 
