# Changelog

Format basat en [Keep a Changelog](https://keepachangelog.com/ca-ES/1.0.0/) i versionat semàntic (SemVer).

## [Unreleased]
### Afegit
- Publicació automàtica d'imatges multi-arch a GHCR (`latest`, semver tags).
- Workflow GitHub Actions per versionat i Release Drafter.

### Canviat
- Dockerfile simplificat (pip + capes cacheables) i etiquetes OCI.

## Històric inicial
Canvis previs a la introducció formal del CHANGELOG estaven etiquetats com `final-v4` a Docker Hub.

---
Per crear una nova versió:
```bash
git tag v1.0.0
git push origin v1.0.0
```
Després edita el draft de release que es generarà automàticament.