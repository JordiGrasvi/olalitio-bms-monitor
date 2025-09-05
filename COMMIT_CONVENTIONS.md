# Convencions de commits

Format basat en Conventional Commits:

```
<type>(scope?): <subject>
```

Tipus habituals:
- feat: nova funcionalitat
- fix: correcció d'error
- chore: tasques de manteniment
- docs: documentació
- ci: pipelines / integració contínua
- test: tests
- refactor: canvi intern sense funcionalitat nova

Regles clau:
- Subject en minúscules, imperatiu, sense punt final.
- Evita frases llargues (>72 caràcters si es pot).

Exemples:
```
feat: afegir monitorització contínua de temperatura
fix(xiaoxiang): corregir parse de voltatge quan manca byte
chore(ci): afegir workflow de build multi-arch
```

El lint s'executa al pipeline; per executar local:
```
npx commitlint --from=HEAD~5 --to=HEAD
```