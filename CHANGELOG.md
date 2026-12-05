# Changelog

Todas las versiones siguen [Semantic Versioning](https://semver.org/lang/es/) (`MAYOR.MENOR.PARCHE`).

## [Sin publicar]
### Añadido
- Dockerfile y pipeline CI: build de la imagen, pruebas unitarias dentro del contenedor, Docker Scout.
- Análisis de calidad y seguridad: SonarCloud, Snyk, Dependency Review, TruffleHog y CodeQL.
- Publicación de la imagen en Docker Hub con etiquetas SemVer.
- Despliegue continuo: staging con pruebas de aceptación y producción con aprobación obligatoria.
- Documentación de la estrategia de branching (GitFlow).
