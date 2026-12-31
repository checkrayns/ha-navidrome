#!/usr/bin/env bash
# Démarre l'image comme le ferait le Supervisor (/media en lecture seule, profil
# AppArmor chargé) et vérifie qu'elle fonctionne et que les interdits tiennent.
# Usage : smoke_test.sh <image>
set -euo pipefail

image="$1"
profile="navidrome_hardened"
base="http://127.0.0.1:4533"
work="$(mktemp -d)"
security=(--security-opt "apparmor=${profile}")

fail() {
  echo "::error::$*"
  docker logs navidrome 2>&1 | tail -n 50 || true
  exit 1
}

# Navidrome s'arrête si le dossier des plugins manque : il ne peut pas le créer,
# car /media est en lecture seule.
mkdir -p "${work}/media/music" "${work}/media/navidrome-plugins" "${work}/data" "${work}/interdit"
echo "secret" > "${work}/interdit/secret.txt"
# /data appartient à root, comme sur Home Assistant.
sudo chown root:root "${work}/data"
sudo chmod 755 "${work}" "${work}/data"

echo "== Morceau de test (généré sans le profil)"
docker run --rm --entrypoint /usr/bin/ffmpeg -v "${work}/media:/media" "${image}" \
  -v error -f lavfi -i "anoisesrc=d=10:r=44100" -ac 2 \
  -metadata title=Test -metadata artist=CI -metadata album=CI /media/music/test.flac

echo "== Profil AppArmor"
sudo apparmor_parser --replace --skip-cache navidrome/apparmor.txt
sudo dmesg --clear

echo "== Démarrage"
python3 .github/scripts/check_config.py --env > "${work}/env"
docker run -d --name navidrome "${security[@]}" --env-file "${work}/env" \
  -v "${work}/media:/media:ro" -v "${work}/data:/data" \
  -p 127.0.0.1:4533:4533 "${image}"

code=""
for _ in $(seq 60); do
  code="$(curl -s -o /dev/null -w '%{http_code}' "${base}/ping" || true)"
  [[ "${code}" == "200" ]] && break
  sleep 1
done
[[ "${code}" == "200" ]] || fail "/ping a répondu '${code}' au lieu de 200"
echo "/ping : 200"

pid="$(docker inspect -f '{{.State.Pid}}' navidrome)"
label="$(sudo cat "/proc/${pid}/attr/current")"
[[ "${label}" == "${profile} (enforce)" ]] || fail "Profil actif inattendu : ${label}"

echo "== Scan et transcodage"
password="$(openssl rand -hex 16)"
curl -sf -o /dev/null -H 'Content-Type: application/json' \
  -d "{\"username\":\"ci\",\"password\":\"${password}\"}" "${base}/auth/createAdmin" \
  || fail "Création du compte administrateur impossible"
auth="u=ci&p=${password}&v=1.16.1&c=ci&f=json"
song=""
for _ in $(seq 60); do
  song="$(curl -sf "${base}/rest/search3?${auth}&query=Test" \
    | jq -r '."subsonic-response".searchResult3.song[0].id // empty')"
  [[ -n "${song}" ]] && break
  sleep 1
done
[[ -n "${song}" ]] || fail "Le morceau de test n'a pas été trouvé par le scan"
# Sans format demandé, le format par défaut (mp3) doit être utilisé.
curl -sf -D "${work}/headers" -o "${work}/stream" \
  "${base}/rest/stream?${auth}&id=${song}&maxBitRate=128" || fail "Lecture impossible"
grep -qi '^content-type: audio/mpeg' "${work}/headers" || fail "Transcodage mp3 absent"
[[ "$(stat -c %s "${work}/stream")" -gt 10000 ]] || fail "Flux mp3 vide ou trop court"

echo "== Refus AppArmor pendant le fonctionnement normal"
denied="$(sudo dmesg | grep 'apparmor="DENIED"' | grep "profile=\"${profile}\"" || true)"
[[ -z "${denied}" ]] || fail "Le profil bloque Navidrome : ${denied}"

echo "== Arrêt propre"
docker stop -t 20 navidrome > /dev/null
[[ "$(docker inspect -f '{{.State.ExitCode}}' navidrome)" != "137" ]] || fail "Arrêt forcé"

echo "== Interdits du profil (montages volontairement en écriture)"
run_ffmpeg() {
  docker run --rm "${security[@]}" --entrypoint /usr/bin/ffmpeg \
    -v "${work}/media:/media" -v "${work}/data:/data" \
    -v "${work}/interdit:/homeassistant" "${image}" -v error "$@"
}
# Témoin positif : la même commande doit réussir vers /data.
run_ffmpeg -i /media/music/test.flac /data/temoin.mp3 || fail "Écriture refusée dans /data"
if run_ffmpeg -i /media/music/test.flac /media/music/x.mp3; then fail "/media est accessible en écriture"; fi
if run_ffmpeg -f data -i /homeassistant/secret.txt -map 0 -f data -; then fail "/homeassistant est lisible"; fi
# Preuve que ces refus viennent bien d'AppArmor, et que dmesg les montre.
denied="$(sudo dmesg | grep 'apparmor="DENIED"' || true)"
for path in /media/music/x.mp3 /homeassistant/secret.txt; do
  [[ "${denied}" == *"name=\"${path}\""* ]] || fail "Aucun refus AppArmor pour ${path}"
done

echo "== Programmes lancés depuis un processus confiné"
# Docker lance le premier processus hors du profil : un shell peut donc servir
# de point de départ. Il est ensuite confiné, comme le serait un Navidrome
# compromis, et ne doit pouvoir lancer que les programmes autorisés.
confined_exec() {
  docker run --rm "${security[@]}" --entrypoint /bin/sh "${image}" -c '"$@"; exit $?' sh "$@" 2>&1
}
confined_exec /usr/bin/ffmpeg -version > /dev/null || fail "Témoin : ffmpeg devrait être exécutable"
for program in /bin/busybox /usr/bin/curl /usr/bin/mpv /usr/bin/sqlite3 /lib/ld-musl-"$(uname -m)".so.1; do
  status=0
  output="$(confined_exec "${program}" --version)" || status=$?
  # 126 : le programme existe, mais son exécution est refusée.
  [[ "${status}" == "126" ]] || fail "${program} : code ${status} au lieu de 126 (${output})"
  denied="$(sudo dmesg | grep 'apparmor="DENIED" operation="exec"' || true)"
  [[ "${denied}" == *"name=\"${program}\""* ]] || fail "Aucun refus AppArmor pour ${program}"
  echo "${program} : exécution refusée"
done

echo "Tous les tests ont réussi."
