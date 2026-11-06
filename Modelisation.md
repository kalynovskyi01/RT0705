&#x20;



##### Fonctionnalités:

L'utilisateur peut consulter la page d'accueil, qui présente une sélection de films et de séries TV tendance (Trending), selon les données fournies par TMDB. Lorsqu'il clique sur un film ou une série, il accède à une page détaillée contenant les informations correspondantes.



Une fonctionnalité de recherche permet à l'utilisateur de rechercher un film ou une série TV à partir de son titre.



Sur la page d'un film ou d'une série TV, l'utilisateur peut ajouter le contenu à ses favoris ou le supprimer de sa liste de favoris.



Depuis son compte personnel, l'utilisateur peut consulter la liste de ses films et séries TV favoris.



##### Acteurs \& schéma général



Flask joue le rôle de backend et de frontend dans notre application.



Le backend sera développé avec Flask afin de gérer la logique métier, les interactions avec la base de données MongoDB ainsi que les communications avec l'API externe TMDB.



Le rendu des pages web sera réalisé à l'aide du moteur de templates Jinja, intégré à Flask.



Ainsi, Flask assurera deux rôles :

\- \*\*Backend :\*\* gestion des données, des routes, de la logique métier et des interactions avec MongoDB et TMDB.

\- \*\*Frontend :\*\* génération et affichage des pages HTML dynamiques à l'aide de Jinja.

\### Acteurs du système



Notre application de gestion d'une vidéothèque comporte deux acteurs principaux et un système externe :



\*\*1. Visiteur :\*\* utilisateur non authentifié qui peut consulter les films et séries TV tendance, rechercher des contenus, consulter leurs fiches détaillées et créer un compte.



\*\*2. Utilisateur authentifié :\*\* utilisateur disposant d'un compte qui peut accéder aux fonctionnalités du visiteur. Il peut également gérer son profil, ajouter ou supprimer des films et séries TV de ses favoris et consulter sa liste de favoris.



\*\*3. TMDB :\*\* système externe qui fournit les données cinématographiques à notre application via son API REST. Il permet de récupérer les informations relatives aux films, aux séries TV, aux genres, aux affiches et aux acteurs.



4 Administrateur

Il va gérer le système dans le cas besoin. Ex: un film qui n'est pas disponible dans TMDB 

