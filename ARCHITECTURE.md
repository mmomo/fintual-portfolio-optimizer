# Pregunta 2: Arquitectura para producción

## Componentes

| Componente | Herramienta | Por qué |
|---|---|---|
| Frontend | React | Ya es parte del stack de Fintual |
| Backend y orquestación | Ruby on Rails | Maneja usuarios y permisos, llama al optimizador y guarda los resultados |
| Optimizador | Python, FastAPI y Docker | Separado para poder actualizarlo sin tocar el resto |
| Base de datos | PostgreSQL | Guarda los portafolios y su historial |
| Despliegue | Google Cloud Run | Ejecuta el contenedor y escala solo, sin administrar servidores |
| CI/CD | GitHub Actions | Corre los tests antes de cada despliegue |
| Monitoreo | Google Cloud Monitoring | Avisa si hay errores o lentitud |

## Decisiones principales

- **Sin Kubernetes al inicio:** es demasiado complejo para un solo servicio. Como uso Docker, se puede migrar después.
- **Historial completo:** se guardan los datos, los parámetros, el resultado y quién lo aprobó, para poder revisar cualquier portafolio.
- **Seguridad:** los usuarios inician sesión y el optimizador solo acepta solicitudes del backend.


Mi experiencia principal es en iOS. No he usado Cloud Run en producción; lo propongo por su simplicidad y validaría costos y límites con el equipo antes de implementarlo.
