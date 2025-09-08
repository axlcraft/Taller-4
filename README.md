
### 9. Sistema de Monitoreo de Salud

Este proyecto consiste en una aplicación para que usuarios puedan registrar, analizar y visualizar métricas de salud, conectando datos con profesionales médicos cuando sea necesario. El microservicio de **autenticación** organiza perfiles de usuarios y profesionales de la salud; el microservicio de **métricas** permite ingresar datos como presión arterial, ritmo cardiaco o peso; el microservicio de **análisis** procesa esta información y genera gráficos y tendencias; y el microservicio de **alertas** envía notificaciones preventivas y recordatorios personalizados. PostgreSQL, MongoDB y Redis permiten un balance óptimo entre almacenamiento histórico, flexibilidad de métricas y rapidez en alertas.
