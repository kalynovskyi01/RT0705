# Configuration du pare-feu UFW

## 1. Objet et périmètre

Ce document présente la politique de filtrage IPv4 prévue pour les trois
serveurs du projet RT0705. La configuration repose uniquement sur UFW. Elle
décrit les règles à appliquer sur chaque hôte ; elle ne signifie pas que le
pare-feu a déjà été activé.

## 2. Topologie et flux autorisés

Le réseau utilisé est `10.11.7.128/28`, avec la passerelle `10.11.7.142`.

| Serveur | Adresse | Flux entrants prévus |
|---|---|---|
| srv1 — Web | `10.11.7.131` | SSH TCP/22 et HTTPS TCP/443 depuis IPv4 |
| srv2 — API Films/Séries | `10.11.7.132` | SSH TCP/22 depuis IPv4 ; Nginx API HTTPS TCP/5001 depuis srv1 |
| srv3 — API Utilisateurs | `10.11.7.133` | SSH TCP/22 depuis IPv4 ; Nginx API HTTPS TCP/5002 depuis srv1 |

La politique générale refuse les connexions entrantes non autorisées et permet
les connexions sortantes. Aucun accès distant à MongoDB n'est prévu : ses ports
hôte sont liés à `127.0.0.1`. Le port TCP/80 et le port applicatif TCP/5000 ne
sont pas publiés sur srv1.

## 3. Paramétrage commun

Le périmètre de cette configuration est IPv4. Dans `/etc/default/ufw`, le
paramètre suivant désactive la gestion IPv6 par UFW :

```ini
IPV6=no
```

Cette option ne désactive pas IPv6 dans le système d'exploitation. La politique
ci-dessous suppose donc que les interfaces et le réseau des serveurs
n'utilisent effectivement pas IPv6.

Sur chaque serveur, les commandes suivantes définissent la politique entrante,
autorisent les connexions sortantes et ouvrent SSH sur TCP/22 depuis toutes
les adresses IPv4, conformément au périmètre retenu :

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
```

## 4. Règles par serveur

### srv1 — interface Web

```bash
sudo ufw allow 443/tcp
```

Le port 443 correspond à Nginx et au certificat HTTPS auto-signé. Aucune règle
n'est ajoutée pour TCP/80 ou TCP/5000.

### srv2 — API Films/Séries

```bash
sudo ufw allow from 10.11.7.131 to 10.11.7.132 port 5001 proto tcp
```

Le port hôte `5001` est publié par le conteneur Nginx HTTPS ; le conteneur
Flask de l'API n'expose que son port interne `5000`.

### srv3 — API Utilisateurs

```bash
sudo ufw allow from 10.11.7.131 to 10.11.7.133 port 5002 proto tcp
```

Le port hôte `5002` est publié par le conteneur Nginx HTTPS ; le conteneur
Flask de l'API n'expose que son port interne `5000`.

Les règles API désignent srv1 comme source autorisée. Avant activation, les
règles UFW existantes doivent être examinées afin de supprimer toute ancienne
autorisation générale sur TCP/5000, TCP/5001 ou TCP/5002.

## 5. Activation et vérification

L'autorisation SSH doit être ajoutée avant l'activation du pare-feu afin de
limiter le risque de perte d'accès distant. Une session SSH déjà ouverte et un
accès console sont recommandés pendant l'opération.

Après application des règles sur chaque serveur :

```bash
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
```

## 6. Filtrage des ports publiés par Docker (`DOCKER-USER`)

### Pourquoi UFW ne suffit pas

Docker publie les ports `5001` et `5002` avec une règle NAT (DNAT) appliquée
dès l'arrivée du paquet. Le trafic est ensuite routé vers le conteneur par la
chaîne `FORWARD`, et non par la chaîne `INPUT` où se trouvent les règles UFW
de la section 4. Sans règle supplémentaire, les APIs restent donc joignables
depuis toute machine du réseau, même avec UFW actif.

Docker réserve la chaîne `DOCKER-USER` à ce besoin : elle est parcourue avant
ses propres règles et Docker ne la modifie pas. Après la traduction d'adresse,
le port de destination vu dans cette chaîne est le port du conteneur (`443`) ;
la règle utilise donc `conntrack --ctorigdstport` pour filtrer sur le port
d'origine publié sur l'hôte (`5001` ou `5002`).

### srv2 — API Films/Séries

Ajouter à la fin de `/etc/ufw/after.rules` :

```text
# Accès au port Docker 5001 réservé à srv1
*filter
:DOCKER-USER - [0:0]
-A DOCKER-USER -p tcp -m conntrack --ctorigdstport 5001 --ctdir ORIGINAL ! -s 10.11.7.131 -j DROP
COMMIT
```

### srv3 — API Utilisateurs

Ajouter à la fin de `/etc/ufw/after.rules` :

```text
# Accès au port Docker 5002 réservé à srv1
*filter
:DOCKER-USER - [0:0]
-A DOCKER-USER -p tcp -m conntrack --ctorigdstport 5002 --ctdir ORIGINAL ! -s 10.11.7.131 -j DROP
COMMIT
```

srv1 n'a pas besoin de cette règle : son seul port publié, `443`, doit rester
accessible à tous les clients.

### Application et persistance

Placer la règle dans `after.rules` la rend persistante : UFW la recharge au
démarrage et à chaque `ufw reload`. La déclaration `:DOCKER-USER - [0:0]`
vide puis recrée le contenu de la chaîne, ce qui évite les doublons.

```bash
sudo ufw reload
sudo iptables -L DOCKER-USER -n -v --line-numbers
```

La règle ne s'applique qu'aux nouvelles connexions ; les connexions déjà
établies se terminent normalement.

### Vérification

```bash
# Depuis srv1 : réponse attendue 200
curl -s -o /dev/null -w '%{http_code}\n' --cacert web_service/api-certs/api-ca-bundle.crt https://10.11.7.132:5001/api/health

# Depuis une autre machine du réseau : délai dépassé attendu
curl -k --max-time 5 https://10.11.7.132:5001/api/health
```

Les compteurs de paquets affichés par `iptables -L DOCKER-USER -n -v`
augmentent lorsque des connexions sont refusées.

### Limites

- Ces règles s'appliquent au moteur de pare-feu `iptables` de Docker, utilisé
  par défaut (Docker 29 sur des hôtes `iptables-nft`). Si Docker est
  configuré avec le moteur `nftables`, la chaîne `DOCKER-USER` n'existe pas et
  un filtrage équivalent doit être écrit en nftables.
- Le filtrage repose sur l'adresse IP source. Il suppose que le réseau
  `10.11.7.128/28` empêche l'usurpation de l'adresse de srv1.
- L'API Utilisateurs reste en plus protégée par la clé `X-API-Key`.
