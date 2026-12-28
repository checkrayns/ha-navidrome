# Navidrome (durci)

## Premier démarrage

1. Placer la musique dans `/media/music`.
2. Démarrer l'add-on et ouvrir l'interface (port 4533).
3. Créer le compte administrateur **avant** d'ouvrir l'accès par le reverse proxy : le premier visiteur peut le créer.

La bibliothèque est analysée au démarrage, puis toutes les 24 h.

## Réglages

Il n'y a pas d'options dans l'interface. Les réglages sont dans la clé `environment:` de `config.yaml` : les changer demande une nouvelle version de l'add-on.

| Réglage | Valeur |
|---|---|
| Musique | `/media/music` (lecture seule) |
| Données | `/data` |
| Analyse automatique | toutes les 24 h |
| Transcodage par défaut | mp3 |
| Partage, jukebox, Gravatar, Last.fm, ListenBrainz, télémétrie | désactivés |
| Services externes | désactivés |

Noms des variables : [documentation de Navidrome](https://www.navidrome.org/docs/usage/configuration/options/).

### Services externes

`ND_ENABLEEXTERNALSERVICES: "false"` coupe toutes les intégrations externes de Navidrome :

- Deezer, Last.fm et ListenBrainz : plus de photos ni de biographies d'artistes venues d'Internet, plus d'envoi des écoutes ;
- la télémétrie ;
- les pochettes de playlists M3U hébergées sur Internet ;
- les images de fond de la page de connexion, remplacées par une image intégrée.

Les pochettes et images présentes dans vos fichiers restent affichées. Ce réglage ne concerne pas les plugins qu'un administrateur installerait.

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
