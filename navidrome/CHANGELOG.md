# Journal des modifications

## 0.66.0-3

- Plugins AudioMuse-AI et NaviBeat Mixes utilisables pour les morceaux et artistes similaires (`ND_AGENTS`). Les fichiers doivent s'appeler `audiomuseai.ndp` et `navibeat-mixes.ndp`.
- `ND_ENABLEEXTERNALSERVICES` passe à `"true"`, car à `"false"` Navidrome vide `ND_AGENTS`. Aucun autre service externe n'est réactivé : chacun est maintenant coupé un par un (Deezer, Last.fm, ListenBrainz, télémétrie, Gravatar, pochettes M3U externes, images de fond de la page de connexion).
- **À surveiller :** un nouveau service externe ajouté par une future version de Navidrome ne sera pas coupé automatiquement. Il faudra le couper lui aussi.
- Montages et profil AppArmor inchangés.

## 0.66.0-2

**Avant la mise à jour, créer le dossier `/media/navidrome-plugins`**, même sans plugin. S'il manque, Navidrome ne démarre pas : `/media` est en lecture seule, il ne peut pas le créer.

- Plugins Navidrome activés, lus dans `/media/navidrome-plugins`. Chaque plugin reste désactivé tant qu'un administrateur ne l'active pas.
- Un plugin peut accéder au réseau selon son manifeste, même si les services externes sont désactivés : lire ses permissions avant de l'activer.
- Aucun droit ajouté : montages et profil AppArmor inchangés.

## 0.66.0-1

Première version durcie, dérivée de navidrome 2.1.18 de
[pol4rfuchs/ha-apps](https://github.com/pol4rfuchs/ha-apps/blob/main/navidrome/CHANGELOG.md).

- Navidrome 0.66.0, image officielle épinglée par digest, sans paquet ni script ajouté.
- Un seul dossier monté : `media`, en lecture seule.
- Suppression de l'accès à la configuration de Home Assistant, à `share` et au son.
- Profil AppArmor réduit : aucune capability, trois programmes exécutables.
- Services externes désactivés (Deezer compris).
- Partage, jukebox, Gravatar, Last.fm, ListenBrainz et télémétrie désactivés.
