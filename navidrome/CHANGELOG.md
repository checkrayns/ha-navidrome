# Journal des modifications

## 0.66.0-1

Première version durcie, dérivée de navidrome 2.1.18 de
[pol4rfuchs/ha-apps](https://github.com/pol4rfuchs/ha-apps/blob/main/navidrome/CHANGELOG.md).

- Navidrome 0.66.0, image officielle épinglée par digest, sans paquet ni script ajouté.
- Un seul dossier monté : `media`, en lecture seule.
- Suppression de l'accès à la configuration de Home Assistant, à `share` et au son.
- Profil AppArmor réduit : aucune capability, trois programmes exécutables.
- Services externes désactivés (Deezer compris).
- Partage, jukebox, Gravatar, Last.fm, ListenBrainz et télémétrie désactivés.
