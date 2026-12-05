# Estrategia de branching (GitFlow) — AutoParts

El repositorio usa **GitFlow**: dos ramas permanentes (`main` y `develop`) y tres tipos
de ramas temporales (`feature/*`, `release/*`, `hotfix/*`). Todo cambio entra por
**pull request**, nunca con push directo, para que el pipeline CI/CD lo revise antes.

```mermaid
gitGraph
   commit id: "inicio"
   branch develop
   checkout develop
   commit id: "pipeline CI"
   branch feature/cd-produccion
   commit id: "ci: staging + produccion"
   checkout develop
   merge feature/cd-produccion
   branch release/1.0.0
   commit id: "release: 1.0.0"
   checkout main
   merge release/1.0.0 tag: "v1.0.0"
   checkout develop
   merge release/1.0.0
   branch feature/health-check
   commit id: "feat: /api/health/"
   checkout develop
   merge feature/health-check
   branch release/1.1.0
   commit id: "release: 1.1.0"
   checkout main
   merge release/1.1.0 tag: "v1.1.0"
   checkout develop
   merge release/1.1.0
   checkout main
   branch hotfix/1.1.1
   commit id: "fix: per_page"
   checkout main
   merge hotfix/1.1.1 tag: "v1.1.1"
   checkout develop
   merge hotfix/1.1.1
```

## Ramas permanentes

| Rama | Propósito | Quién escribe | Protección |
|------|-----------|---------------|------------|
| `main` | Código **en producción**. Cada merge aquí es una versión liberada y se etiqueta con SemVer (`vX.Y.Z`). | Solo vía PR desde `release/*` o `hotfix/*`. | PR obligatorio, 1 aprobación, todos los checks en verde (Build, SonarCloud, Snyk, GHAS), sin force-push ni borrado. |
| `develop` | Rama de **integración**: aquí se juntan las features terminadas. Cada push despliega a *staging*. | Solo vía PR desde `feature/*` (y back-merge de `release/*` y `hotfix/*`). | PR obligatorio y check "Build + Tests + Docker Scout" en verde. |

## Ramas temporales

| Rama | Nace de | Se fusiona en | Para qué | Ejemplo |
|------|---------|---------------|----------|---------|
| `feature/<nombre>` | `develop` | `develop` | Desarrollar **una** funcionalidad nueva aislada, sin romper lo que otros integran. | `feature/cd-produccion`, `feature/health-check` |
| `release/<X.Y.Z>` | `develop` | `main` **y** `develop` | Congelar lo que va a salir: solo ajustes finales (versión, CHANGELOG). Mientras tanto `develop` sigue recibiendo features. | `release/1.0.0` |
| `hotfix/<X.Y.Z>` | `main` | `main` **y** `develop` | Corregir un error urgente **en producción** sin esperar el ciclo normal ni arrastrar features a medio hacer. | `hotfix/1.1.1` |

Después de fusionar una `release/*` o `hotfix/*` en `main`, se hace el **back-merge** a
`develop` para que la corrección no se pierda en la siguiente versión. Luego la rama
temporal se borra.

## Versionamiento semántico (SemVer `MAYOR.MENOR.PARCHE`)

| Cambia | Cuándo | Ejemplo en este repo |
|--------|--------|----------------------|
| **MAYOR** | Cambio incompatible (rompe la API o el uso anterior). | `1.x.x` → `2.0.0` |
| **MENOR** | Funcionalidad nueva compatible con lo anterior. | `v1.0.0` → `v1.1.0` (nuevo endpoint `/api/health/`) |
| **PARCHE** | Corrección de error compatible. | `v1.1.0` → `v1.1.1` (hotfix de `per_page`) |

El tag `vX.Y.Z` se crea sobre `main` al publicar un *Release* en GitHub. Ese tag dispara
el pipeline que publica la imagen `usuario/autoparts:X.Y.Z` en Docker Hub y, tras la
aprobación, la despliega en producción.

## Convención de commits

`tipo(alcance): descripción` + cuerpo explicando **qué** se hizo, **por qué** y **cómo**.
Tipos: `feat`, `fix`, `ci`, `docs`, `test`, `chore`, `release`.
