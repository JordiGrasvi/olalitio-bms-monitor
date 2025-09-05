# Publicació a GHCR

La imatge es construeix i publica automàticament a `ghcr.io/jordigrasvi/olalitio-bms-monitor:latest` en cada push a `main`.

## Triggers del workflow
- Canvis al `Dockerfile` o fitxers de codi principals
- Canvis al mateix workflow
- Execució manual (workflow_dispatch)

## Afegir un tag específic
Crea un release o afegeix un tag git i després l'executaràs manualment (pots ampliar el workflow per tags si cal).

## Ús local
```bash
docker build -t ghcr.io/jordigrasvi/olalitio-bms-monitor:dev .
```

## Login opcional
GitHub Packages permet pull públic sense login si el repo és públic. Per fer push manual:
```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u <usuari> --password-stdin
```
