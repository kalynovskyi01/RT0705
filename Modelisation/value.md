# Exemples des fichiers `.env`

Les valeurs ci-dessous sont **fictives**. Ce document explique les variables
utilisées par le projet ; il n'est pas chargé automatiquement par Docker
Compose. Copiez chaque bloc dans le fichier indiqué et remplacez les valeurs
se terminant par `A_REMPLACER`. Ne mettez jamais de vrais secrets dans ce
document.

Les adresses `192.0.2.x` sont réservées à la documentation. Remplacez-les par
les adresses privées réelles des serveurs.

## 1. `movies_service/.env` — srv2

```dotenv
SECRET_KEY=CLE_FLASK_MOVIES_A_REMPLACER
TMDB_API_TOKEN=JETON_TMDB_A_REMPLACER
TMDB_API_KEY=MEME_JETON_TMDB_A_REMPLACER
MONGO_LOGIN=UTILISATEUR_ADMIN_MONGO_A_REMPLACER
MONGO_PASSWORD=MOT_DE_PASSE_ADMIN_MONGO_A_REMPLACER
MONGO_API_PASSWORD=MOT_DE_PASSE_UTILISATEUR_API_MONGO_A_REMPLACER
MONGO_DATABASE=NOM_BASE_MOVIES_A_REMPLACER
MONGO_URI=mongodb://UTILISATEUR_API_MONGO_A_REMPLACER:MOT_DE_PASSE_URL_ENCODE_A_REMPLACER@db_movies:27017/NOM_BASE_MOVIES_A_REMPLACER?authSource=NOM_BASE_MOVIES_A_REMPLACER
FLASK_DEBUG=false
PORT=5000
```

- `SECRET_KEY` protège les fonctions Flask qui nécessitent une clé secrète ;
  utilisez une longue valeur aléatoire.
- `TMDB_API_TOKEN` est lu par le service TMDB. La configuration lit aussi
  `TMDB_API_KEY` : gardez les deux valeurs identiques tant que ces deux noms
  existent dans le code.
- `MONGO_LOGIN` et `MONGO_PASSWORD` servent à initialiser le compte
  administrateur MongoDB. L'API ne devrait pas se connecter avec ce compte.
- `MONGO_API_PASSWORD` est le mot de passe du compte applicatif créé par
  `movies_service/init.js`. Utilisez ce compte dans `MONGO_URI`.
- `db_movies` est le nom du service MongoDB sur le réseau Compose. Depuis un
  conteneur, utilisez ce nom et le port interne `27017`, pas `localhost` ni le
  port hôte.
- Le nom de la base et le compte dans `MONGO_URI` doivent correspondre à ceux
  de `movies_service/init.js`. Encodez les caractères spéciaux du mot de passe
  pour une URL MongoDB.
- `PORT` existe dans le fichier actuel, mais Gunicorn est configuré pour
  écouter sur `5000` ; cette variable n'est pas nécessaire actuellement.

## 2. `users_service/.env` — srv3

```dotenv
SECRET_KEY=CLE_FLASK_USERS_A_REMPLACER
MONGO_LOGIN=UTILISATEUR_ADMIN_MONGO_A_REMPLACER
MONGO_PASSWORD=MOT_DE_PASSE_ADMIN_MONGO_A_REMPLACER
MONGO_API_PASSWORD=MOT_DE_PASSE_UTILISATEUR_API_MONGO_A_REMPLACER
MONGO_DATABASE=NOM_BASE_USERS_A_REMPLACER
MONGO_URI=mongodb://UTILISATEUR_API_MONGO_A_REMPLACER:MOT_DE_PASSE_URL_ENCODE_A_REMPLACER@db_users:27017/NOM_BASE_USERS_A_REMPLACER?authSource=NOM_BASE_USERS_A_REMPLACER
USERS_API_SECRET=SECRET_PARTAGE_WEB_ET_USERS_API_A_REMPLACER
FLASK_DEBUG=false
DEBUG=false
```

- Les variables MongoDB ont le même rôle que sur srv2. `db_users` est le nom
  du service MongoDB dans ce Compose.
- Le compte et la base dans `MONGO_URI` doivent correspondre à
  `users_service/init.js`. Le mot de passe doit correspondre à
  `MONGO_API_PASSWORD` et être encodé pour une URL.
- `USERS_API_SECRET` doit être une longue valeur aléatoire, identique dans
  l'environnement Web sur srv1 et celui de l'API sur srv3.
- Le code lit `FLASK_DEBUG`. `DEBUG` est présent dans le fichier actuel, mais
  n'est pas lu par la configuration actuelle.

## 3. `web_service/flask_web/.env` — srv1

```dotenv
SECRET_KEY=CLE_FLASK_WEB_A_REMPLACER
API_BASE_URL=http://192.0.2.10:5001
USERS_API_URL=http://192.0.2.11:5002
USERS_API_SECRET=MEME_SECRET_QUE_USERS_API_A_REMPLACER
FLASK_DEBUG=false
```

- `API_BASE_URL` est l'adresse de l'API Films/Séries sur srv2.
- `USERS_API_URL` est l'adresse de l'API Utilisateurs sur srv3.
- Remplacez les adresses d'exemple par celles de vos serveurs. Le projet utilise
  actuellement HTTP sur le réseau privé ; si vous activez TLS entre les
  serveurs, utilisez `https://`.
- `USERS_API_SECRET` doit être identique à la valeur de `USERS_API_SECRET`
  dans `users_service/.env`.
- `SECRET_KEY` doit être propre au service Web et généré aléatoirement.

## Rappels

- Chaque service lit son propre fichier `.env`. Le Compose Web se trouve dans
  `web_service/` et charge `web_service/flask_web/.env`.
- Les noms de bases et comptes MongoDB doivent correspondre aux scripts
  `init.js`. Les valeurs ci-dessus sont des exemples à remplacer.
- Gardez les vrais fichiers `.env` hors de Git et ne partagez pas leurs
  valeurs.
