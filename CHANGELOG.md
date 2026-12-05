# Changelog

Todas las versiones siguen [Semantic Versioning](https://semver.org/lang/es/) (`MAYOR.MENOR.PARCHE`).

## [1.1.1] - 2026-12-05
### Corregido
- `/api/productos/` respondía error 500 con `per_page` no numérico, cero o negativo. Ahora se valida y se limita entre 1 y 100.

## [1.1.0] - 2026-12-05
### Añadido
- Endpoint `/api/health/` (health check) usado por el pipeline para verificar los despliegues.
- Medición de cobertura de pruebas (coverage.py) enviada a SonarCloud.

## [1.0.0] - 2026-12-05
### Añadido
- Dockerfile y pipeline CI: build de la imagen, pruebas unitarias dentro del contenedor, Docker Scout.
- Análisis de calidad y seguridad: SonarCloud, Snyk, Dependency Review, TruffleHog y CodeQL.
- Publicación de la imagen en Docker Hub con etiquetas SemVer.
- Despliegue continuo: staging con pruebas de aceptación y producción con aprobación obligatoria.
- Documentación de la estrategia de branching (GitFlow).

### Seguridad
- Se elimina una clave hardcodeada detectada por Snyk Code (`transbank_config.py`, no se usaba).
- Se quita la dependencia alias `django-rest-framework` (CVE-2018-25045).
- Dependencias del pipeline bloqueadas con hash en `requirements.lock` (reglas Sonar S8541/S8544).
- Actions fijadas a hash de commit y permisos mínimos por job (regla Sonar S7637).

### Corregido
- Los jobs de despliegue usan `always()` para no saltarse cuando Sonar/Snyk quedan *skipped*.
- Docker Scout se reintenta una vez si la descarga de la herramienta falla (error 403 temporal).
- SonarCloud ya no mide cobertura sobre los archivos de pruebas.
