# Navidrome durci pour Home Assistant

Un seul add-on : [Navidrome](https://www.navidrome.org/), serveur de musique compatible Subsonic, avec le strict minimum de droits. Architectures : `aarch64` (Raspberry Pi 5) et `amd64`.

## Installation

1. Dans Home Assistant : **Paramètres → Applications → Boutique → ⋮ → Dépôts**.
2. Ajouter `https://github.com/checkrayns/ha-navidrome`.
3. Placer la musique dans `/media/music`.
4. Créer le dossier `/media/navidrome-plugins`, même sans plugin : s'il manque, Navidrome ne démarre pas.
5. Installer **Navidrome (durci)**, le démarrer, puis créer **tout de suite** le compte administrateur sur le port 4533 : tant qu'il n'existe pas, le premier visiteur peut le créer.

L'image est construite sur votre machine. Voir la [documentation de l'add-on](navidrome/DOCS.md) pour les réglages, le reverse proxy et les sauvegardes.

> **Sauvegardes :** excluez `media` de la sauvegarde automatique de Home Assistant, sinon toute la musique y est copiée.

## Différences avec l'original

| | Original (2.1.18) | Cette version |
|---|---|---|
| Dossiers montés | `homeassistant_config`, `media`, `share`, `app_config` en écriture | `media` en lecture seule |
| Périphériques | `/dev/snd` | aucun |
| Image | image officielle + bash, jq, bashio, scripts | image officielle seule, épinglée par digest |
| Source de l'image | préconstruite sur GHCR | construite localement par le Supervisor |
| AppArmor | tous les binaires, 6 capabilities | Navidrome, ffmpeg et ffprobe, aucune capability |
| Réglages | options dans l'interface | fixés dans `config.yaml` |

## Mettre à jour Navidrome

[Renovate](https://github.com/apps/renovate) ouvre une PR trois jours après la publication d'une version. Elle change le tag et le digest dans `navidrome/Dockerfile`, et la version dans `navidrome/config.yaml`. Rien n'est fusionné automatiquement.

1. Lire les [notes de version de Navidrome](https://github.com/navidrome/navidrome/releases).
2. Ajouter une entrée dans `navidrome/CHANGELOG.md`, sur la branche de la PR.
3. Attendre que la CI soit verte, puis fusionner.
4. Mettre à jour depuis Home Assistant, après une sauvegarde de l'add-on.

**À la main**, sans Renovate : changer le tag **et** le digest dans le Dockerfile (`docker buildx imagetools inspect deluan/navidrome:X.Y.Z` affiche le digest), puis passer `version` à `X.Y.Z-1` dans `config.yaml`.

Toute modification de `navidrome/` demande une nouvelle version, sinon la CI échoue. Si Navidrome ne change pas de version, augmenter seulement le suffixe (`-2`, `-3`…).

## Crédits et licences

Dérivé de [pol4rfuchs/ha-apps](https://github.com/pol4rfuchs/ha-apps), © 2026 Pol4rFuchs, sous licence Apache 2.0. Les fichiers repris ont été modifiés et les autres add-ons supprimés ; l'historique Git conserve l'original.

- Ce dépôt : Apache 2.0, voir [LICENSE](LICENSE), [texte complet](LICENSES/Apache-2.0.txt) et [NOTICE](NOTICE).
- Navidrome : GPL-3.0, voir [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Projet non officiel, sans lien avec Navidrome, Home Assistant ou Pol4rFuchs.
