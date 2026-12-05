# AutoParts — CI/CD (AUY1102 Ciclo de Vida del Software)

Tienda de repuestos (Django + DRF) con un pipeline CI/CD completo en GitHub Actions.

## Estrategia de branching
GitFlow con `main`, `develop`, `feature/*`, `release/*` y `hotfix/*`.
Detalle del propósito de cada rama y de SemVer en [docs/ESTRATEGIA_BRANCHING.md](docs/ESTRATEGIA_BRANCHING.md).

## Pipeline CI/CD (`.github/workflows/ci-cd.yml`)

| Evento | Qué se ejecuta |
|--------|----------------|
| PR a `develop` | Build + pruebas unitarias en contenedor + Docker Scout + GHAS |
| Push a `develop` | Lo anterior + publica `:develop` + despliega a **staging** + pruebas de aceptación |
| PR a `main` | Todo lo anterior + **SonarCloud** + **Snyk** (+ Dependency Review) |
| Push a `main` | CI + publica `:latest` + staging |
| Tag `vX.Y.Z` | CI + publica `:X.Y.Z` + staging + **producción (requiere aprobación)** |

Jobs:
1. **Build + Tests + Docker Scout**: construye la imagen, corre las pruebas unitarias dentro del contenedor y busca CVEs críticas.
2. **SonarCloud**: análisis estático de calidad con Quality Gate (PR a `main`).
3. **Snyk**: vulnerabilidades en dependencias y en el código (PR a `main`).
4. **GitHub Advanced Security**: Dependency Review, escaneo de secretos (TruffleHog) y CodeQL.
5. **Publicar**: sube la imagen a Docker Hub solo si ningún control anterior falló.
6. **Staging + aceptación**: levanta la imagen publicada y corre `pruebas_aceptacion/`.
7. **Producción**: solo para tags SemVer, después de staging y con aprobación manual (environment `production`).

Si cualquier control de calidad o seguridad falla, los jobs siguientes no se ejecutan: **no hay despliegue**.

Seguridad del propio pipeline: actions fijadas a hash de commit, permisos mínimos por job, valores de GitHub pasados como variables de entorno y dependencias del job de Snyk instaladas desde `requirements.lock` (versiones exactas con hash SHA256).

## Ejecutar en local
```bash
cp .env.example .env
docker build -t autoparts .
docker run --rm -p 8000:8000 --env-file .env autoparts
# Pruebas unitarias
docker run --rm --env-file .env autoparts python manage.py test -v 2
# Pruebas de aceptación (con la app corriendo)
BASE_URL=http://localhost:8000 python -m unittest pruebas_aceptacion/test_aceptacion.py -v
```

## Licencia
Este proyecto está licenciado bajo la Licencia MIT - consulta el archivo [LICENSE](./LICENSE) para más detalles.
