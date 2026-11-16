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

## 6. Limite liée aux ports Docker

Les APIs sont publiées par Docker sur les ports hôte TCP/5001 et TCP/5002.
Selon le chemin réseau utilisé par Docker, les paquets redirigés vers un
conteneur peuvent ne pas être filtrés par les règles UFW classiques de la
chaîne d'entrée. Ce document n'inclut volontairement aucune règle de
transfert propre à Docker.

En conséquence, les règles UFW ci-dessus décrivent la politique souhaitée,
mais ne garantissent pas à elles seules que les ports API publiés par Docker
soient accessibles uniquement depuis srv1. Cette restriction doit être
confirmée au niveau de la passerelle réseau ou du pare-feu réseau. Les
connexions SSH restent, conformément au périmètre du projet, autorisées depuis
toutes les adresses IPv4.
