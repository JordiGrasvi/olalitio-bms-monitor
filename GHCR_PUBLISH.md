# Publicació a GHCR

La imatge es construeix i publica automàticament a `ghcr.io/jordigrasvi/olalitio-bms-monitor:latest` en cada push a `main`.

## Triggers del workflow
- Canvis al `Dockerfile` o fitxers de codi principals
- Canvis al mateix workflow
- Execució manual (workflow_dispatch)

## Afegir un tag específic
Crea un release o afegeix un tag git i després l'executaràs manualment (pots ampliar el workflow per tags si cal).

## Versionat Semàntic
El workflow genera automàticament tags quan es fa push d'un tag git `vX.Y.Z`:

- `ghcr.io/jordigrasvi/olalitio-bms-monitor:vX.Y.Z`
- `ghcr.io/jordigrasvi/olalitio-bms-monitor:vX.Y`
- `ghcr.io/jordigrasvi/olalitio-bms-monitor:vX`
- `ghcr.io/jordigrasvi/olalitio-bms-monitor:latest` (si ve de main o release)

### Exemple
```bash
git tag v1.2.0
git push origin v1.2.0
```
Després del workflow tindràs: `v1.2.0`, `v1.2`, `v1`, `latest`.

Pots fixar entorns de producció a `v1.2` o `v1` per estabilitat i fer test amb `latest`.

## Ús local
```bash
docker build -t ghcr.io/jordigrasvi/olalitio-bms-monitor:dev .
```

## Login opcional
GitHub Packages permet pull públic sense login si el repo és públic. Per fer push manual:
```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u <usuari> --password-stdin
```
