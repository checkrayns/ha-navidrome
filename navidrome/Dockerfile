# Modifié par rapport à pol4rfuchs/ha-apps : image officielle seule, sans paquet
# ni script ajouté. L'ENTRYPOINT officiel (/app/navidrome) est conservé.
# Mise à jour : changer ensemble le tag et le digest (voir README.md).
FROM deluan/navidrome:0.66.0@sha256:3df0fca81d2b81d3ccff31ab654dff091f87925aaf88ff1724fc4a6baed2e04f

# Fournis par le Supervisor lors de la construction locale.
ARG BUILD_VERSION
ARG BUILD_ARCH

LABEL \
  io.hass.version="${BUILD_VERSION}" \
  io.hass.type="app" \
  io.hass.arch="${BUILD_ARCH}"
