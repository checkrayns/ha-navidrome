# Navidrome (durci)

## Premier démarrage

1. Placer la musique dans `/media/music`.
2. Créer le dossier `/media/navidrome-plugins`, même sans plugin : s'il manque, Navidrome ne démarre pas (voir [Plugins](#plugins)).
3. Démarrer l'add-on et ouvrir l'interface (port 4533).
4. Créer le compte administrateur **avant** d'ouvrir l'accès par le reverse proxy : le premier visiteur peut le créer.

La bibliothèque est analysée au démarrage, puis toutes les 24 h.

## Réglages

Il n'y a pas d'options dans l'interface. Les réglages sont dans la clé `environment:` de `config.yaml` : les changer demande une nouvelle version de l'add-on.

| Réglage | Valeur |
|---|---|
| Musique | `/media/music` (lecture seule) |
| Données | `/data` |
| Plugins | activés, dossier `/media/navidrome-plugins` (lecture seule) |
| Analyse automatique | toutes les 24 h |
| Transcodage par défaut | mp3 |
| Partage, jukebox, Gravatar, Last.fm, ListenBrainz, télémétrie | désactivés |
| Services externes | coupés un par un (voir [Services externes](#services-externes)) |

Noms des variables : [documentation de Navidrome](https://www.navidrome.org/docs/usage/configuration/options/).

### Services externes

`ND_ENABLEEXTERNALSERVICES` vaut `"true"`, car à `"false"` Navidrome vide `ND_AGENTS` : les plugins AudioMuse-AI et NaviBeat Mixes ne seraient plus interrogés, et le bouton « Mix instantané » disparaîtrait. Ce réglage ne coupe donc plus tout d'un coup : **chaque service est coupé un par un**.

| Service | Réglage |
|---|---|
| Deezer (photos, biographies) | `ND_DEEZER_ENABLED: "false"` |
| Last.fm (biographies, envoi des écoutes) | `ND_LASTFM_ENABLED: "false"` |
| ListenBrainz (recommandations, envoi des écoutes) | `ND_LISTENBRAINZ_ENABLED: "false"` |
| Télémétrie | `ND_ENABLEINSIGHTSCOLLECTOR: "false"` |
| Gravatar | `ND_ENABLEGRAVATAR: "false"` |
| Pochettes de playlists M3U hébergées sur Internet | `ND_ENABLEM3UEXTERNALALBUMART: "false"` |
| Images de fond de la page de connexion | `ND_UILOGINBACKGROUNDURL` : image intégrée |

**À chaque mise à jour de Navidrome, chercher dans les notes de version les nouveaux services externes.** Un service ajouté et actif par défaut ne serait pas coupé : il faut ajouter son réglage dans `config.yaml` et dans ce tableau.

`ND_AGENTS: "audiomuseai,navibeat-mixes"` donne les plugins à interroger, dans cet ordre, pour les morceaux et artistes similaires. Un plugin absent ou désactivé est ignoré.

Les pochettes et images présentes dans vos fichiers restent affichées. Les pages d'albums et d'artistes peuvent afficher un lien vers MusicBrainz, ouvert seulement si vous cliquez dessus.

### Plugins

**Le dossier `/media/navidrome-plugins` doit exister avant le démarrage, donc avant la mise à jour vers 0.66.0-2.** L'add-on ne peut pas le créer, car `/media` est en lecture seule : s'il manque, Navidrome s'arrête au démarrage. Le créer par le partage Samba ou dans un terminal :

```sh
mkdir -p /media/navidrome-plugins
```

Pour installer un plugin :

1. Copier son fichier `.ndp` dans ce dossier.
2. Redémarrer l'add-on.
3. L'activer dans l'interface de Navidrome, avec un compte administrateur. Un nouveau plugin est toujours désactivé au départ, et un plugin dont le fichier change est désactivé de nouveau.

**Un plugin peut accéder au réseau selon son manifeste**, même si les services externes sont coupés. Avec la permission `http`, il peut joindre les hôtes listés dans `requiredHosts` ou, sans cette liste, toute adresse publique. Il peut aussi atteindre le réseau local si le manifeste contient une adresse IP locale ou `*`. Avant d'activer un plugin, lire ses permissions et n'installer que des plugins de confiance. La page du plugin permet de limiter les hôtes autorisés.

Les plugins n'ajoutent aucun droit à l'add-on : mêmes montages, même profil AppArmor. Leurs données sont dans `/data/plugins`.

#### AudioMuse-AI

- Le fichier doit s'appeler `audiomuseai.ndp` : Navidrome identifie un plugin par son nom de fichier, qui doit correspondre à `ND_AGENTS`. De même, `navibeat-mixes.ndp` pour NaviBeat Mixes.
- Indiquer l'adresse du serveur AudioMuse-AI sur la page du plugin.
- Son manifeste autorise tous les hôtes (`*`), réseau local compris. Sur la page du plugin, limiter les hôtes autorisés à celui du serveur AudioMuse-AI.

## Reverse proxy

- N'exposer que le reverse proxy, en HTTPS. Ne jamais rediriger le port 4533 depuis Internet.
- Navidrome ignore les en-têtes d'adresse du proxy : la limite de tentatives de connexion est donc commune à tous les visiteurs du proxy. Ajouter une limite par adresse dans le proxy.
- Choisir un mot de passe long, différent de ceux des autres services de la machine.

## Sauvegardes

- **Exclure `media` de la sauvegarde automatique de Home Assistant** (Paramètres → Système → Sauvegardes), sinon toute la musique y est copiée. La sauvegarder à part.
- La sauvegarde de l'add-on contient la base (comptes, playlists, écoutes) et l'image construite localement. Les caches d'images et de transcodage sont exclus.
- La chiffrer : avec le réglage par défaut de Navidrome, les mots de passe des comptes sont stockés dans la base avec une clé publique connue.

## Limites connues

- **Navidrome tourne en root dans le conteneur**, car `/data` appartient à root. Le profil AppArmor limite ce root : pas de capability, aucun programme lançable hors ffmpeg et ffprobe, écriture seulement dans `/data` et les fichiers temporaires.
- Sans capability, un fichier de musique non lisible par root ou par « autres » (par exemple `0600` avec un autre propriétaire) est ignoré.
- Les playlists et pochettes ne peuvent pas être écrites dans le dossier de musique.
- Un terminal ouvert depuis l'hôte (`docker exec`) reste possible, mais il est soumis au même profil et presque inutilisable.

## Passer de l'add-on d'origine à celui-ci

Les données ne sont pas reprises : c'est un add-on distinct. Arrêter l'ancien avant de démarrer celui-ci, car ils utilisent le même port.
