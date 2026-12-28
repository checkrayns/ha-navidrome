#!/usr/bin/env python3
"""Vérifie que l'add-on garde le strict minimum de droits.

Usage : check_config.py               contrôle la politique
        check_config.py --base REF    contrôle aussi que toute modification de
                                      navidrome/ depuis REF change la version
        check_config.py --env         affiche `environment:` au format --env-file

Le contrôle est une liste blanche : toute clé inconnue de config.yaml échoue, y
compris un futur privilège qui n'existe pas encore aujourd'hui.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

ALLOWED_KEYS = {
    "name", "version", "slug", "description", "url", "arch", "init", "apparmor",
    "map", "ports", "ports_description", "webui", "watchdog", "backup_exclude",
    "environment",
}
EXPECTED = {
    "slug": "navidrome_hardened",
    "arch": ["aarch64", "amd64"],
    "map": [{"type": "media", "read_only": True}],
    "ports": {"4533/tcp": 4533},
}
IMAGE = re.compile(r"FROM deluan/navidrome:(\d+\.\d+\.\d+)@sha256:[0-9a-f]{64}")
# Contenu exact du profil, commentaires exclus. Changer apparmor.txt oblige à
# changer aussi cette liste : l'élargissement d'un droit est ainsi visible.
APPARMOR_RULES = """
#include <tunables/global>
profile navidrome_hardened flags=(attach_disconnected,mediate_deleted) {
#include <abstractions/base>
network inet stream,
network inet6 stream,
network inet dgram,
network inet6 dgram,
signal (receive) peer=unconfined,
signal (receive) peer=runc,
signal (send,receive) peer=@{profile_name},
/app/ r,
/app/navidrome mrix,
/usr/bin/ffmpeg mrix,
/usr/bin/ffprobe mrix,
/lib/**.so* mr,
/usr/lib/**.so* mr,
/data/{,**} rwk,
/media/{,**} r,
/tmp/{,**} rwk,
/var/tmp/{,**} rwk,
/etc/{hosts,resolv.conf,nsswitch.conf} r,
/etc/{passwd,group} r,
/etc/ssl/{,**} r,
/usr/share/ca-certificates/{,**} r,
@{PROC}/@{pid}/{cgroup,mountinfo} r,
@{PROC}/sys/net/core/somaxconn r,
/sys/fs/cgroup/{,**/}cpu.max r,
deny /etc/inittab r,
deny /sys/kernel/mm/hugepages/ r,
deny /sys/devices/system/node/ r,
}
""".strip().split("\n")


def same(value, expected):
    """Compare aussi les types : True ne vaut pas 1 ni "true"."""
    return repr(value) == repr(expected)


def check_config(config):
    for key in sorted(set(config) - ALLOWED_KEYS):
        yield f"config.yaml : clé non autorisée `{key}`"
    for key, expected in EXPECTED.items():
        if not same(config.get(key), expected):
            yield f"config.yaml : `{key}` doit valoir {expected}, trouvé {config.get(key)}"
    if config.get("apparmor") is not True:
        yield "config.yaml : `apparmor` doit valoir true"
    for key, value in (config.get("environment") or {}).items():
        if not isinstance(value, str):
            yield f"config.yaml : `{key}` doit être une chaîne entre guillemets"


def check_dockerfile(text, version):
    lines = re.sub(r"\\\n", " ", re.sub(r"(?m)^\s*#.*\n", "", text)).splitlines()
    lines = [line.strip() for line in lines if line.strip()]
    for line in lines:
        if line.split()[0].upper() not in {"FROM", "ARG", "LABEL"}:
            yield f"Dockerfile : instruction non autorisée `{line}`"
    images = [line for line in lines if line.upper().startswith("FROM")]
    match = IMAGE.fullmatch(images[0]) if len(images) == 1 else None
    if not match:
        yield "Dockerfile : un seul FROM deluan/navidrome:X.Y.Z@sha256:... est attendu"
    elif not re.fullmatch(re.escape(match[1]) + r"-\d+", str(version)):
        yield f"config.yaml : version {version} incohérente avec l'image {match[1]}"


def apparmor_rules(text):
    """Lignes utiles du profil, espaces normalisés. `#include` n'est pas un commentaire."""
    for line in text.split("\n"):
        rule = " ".join(line.split())
        if rule and not (rule.startswith("#") and not re.match(r"#\s*include", rule)):
            yield rule


def check_apparmor(text):
    rules = list(apparmor_rules(text))
    for rule in rules:
        if rule not in APPARMOR_RULES:
            yield f"apparmor.txt : règle non autorisée `{rule}`"
    for rule in APPARMOR_RULES:
        if rule not in rules:
            yield f"apparmor.txt : règle attendue absente `{rule}`"
    if sorted(rules) == sorted(APPARMOR_RULES) and rules != APPARMOR_RULES:
        yield "apparmor.txt : l'ordre des règles a changé"
    elif len(rules) != len(set(rules)):
        yield "apparmor.txt : règle en double"


def check_layout(root):
    """Le Supervisor lit tout fichier config.* du dépôt, ainsi que build.*."""
    for path in root.rglob("*"):
        relative = path.relative_to(root).as_posix()
        if relative.startswith(".git/") or relative == "navidrome/config.yaml":
            continue
        if path.suffix in {".yaml", ".yml", ".json"} and path.stem in {"config", "build"}:
            yield f"{relative} : fichier de configuration supplémentaire interdit"


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, encoding="utf-8"
    ).stdout


def check_version_bump(root, base, version):
    """Sans nouvelle version, Home Assistant ne proposerait pas la mise à jour."""
    changed = git(root, "diff", "--name-only", base, "HEAD", "--", "navidrome/").split()
    if not changed:
        return
    previous = yaml.safe_load(git(root, "show", f"{base}:navidrome/config.yaml")).get("version")
    if str(previous) == str(version):
        yield f"navidrome/ a changé sans changer la version ({version}) : {', '.join(changed)}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", action="store_true")
    parser.add_argument("--base")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    options = parser.parse_args()
    root = options.root
    addon = root / "navidrome"
    config = yaml.safe_load((addon / "config.yaml").read_text(encoding="utf-8"))

    if options.env:
        for key, value in config["environment"].items():
            print(f"{key}={value}")
        return 0

    errors = [
        *check_config(config),
        *check_dockerfile((addon / "Dockerfile").read_text(encoding="utf-8"), config.get("version")),
        *check_apparmor((addon / "apparmor.txt").read_text(encoding="utf-8")),
        *check_layout(root),
    ]
    if options.base:
        errors += check_version_bump(root, options.base, config.get("version"))
    for error in errors:
        print(f"::error::{error}")
    if not errors:
        print("Politique respectée.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
