# Documentación Técnica - Sistema de Monitoreo de Salud (SMS)

## Tabla de Contenidos
1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Decisiones de Diseño](#decisiones-de-diseño)
4. [Microservicios](#microservicios)
5. [Bases de Datos](#bases-de-datos)
6. [Flujo de Datos](#flujo-de-datos)
7. [Comunicación entre Servicios](#comunicación-entre-servicios)
8. [Despliegue y Configuración](#despliegue-y-configuración)

## Resumen Ejecutivo

El Sistema de Monitoreo de Salud es una aplicación web desarrollada con arquitectura de microservicios que permite a los usuarios registrar y analizar métricas de salud, conectando los datos con profesionales médicos cuando es necesario. El sistema está diseñado para ser escalable, mantenible y resiliente.

### Características principales:
- **Registro de métricas de salud**: Presión arterial, ritmo cardíaco, peso
- **Análisis automático**: Procesamiento y visualización de datos
- **Sistema de alertas**: Notificaciones preventivas basadas en umbrales de salud
- **Autenticación de usuarios**: Gestión de usuarios regulares y profesionales médicos
- **Interfaz web intuitiva**: Dashboard con gráficas y reportes

## Arquitectura del Sistema

El sistema utiliza un patrón de arquitectura de microservicios con los siguientes componentes:

```plantuml
@startuml architecture_overview
!theme plain
skinparam backgroundColor #FAFAFA
skinparam componentStyle uml2

' Frontend y Gateway
cloud "Internet" as internet
rectangle "Frontend (Flask)" as frontend #E8F4FD
rectangle "API Gateway (FastAPI)" as gateway #FFF2CC

' Microservicios
package "Microservicios" {
    rectangle "Authentication\nService" as auth #D5E8D4
    rectangle "Metrics\nService" as metrics #FFE6CC  
    rectangle "Analysis\nService" as analysis #F8CECC
    rectangle "Alerts\nService" as alerts #E1D5E7
}

' Bases de datos
database "MongoDB\n(auth-db)" as mongodb #E8F4FD
database "PostgreSQL\n(metrics-db)" as postgres1 #E8F4FD  
database "PostgreSQL\n(analisis-db)" as postgres2 #E8F4FD
database "Redis\n(alerts-db)" as redis #E8F4FD

' Conexiones
internet --> frontend : HTTP
frontend --> gateway : REST API
gateway --> auth : HTTP/8001
gateway --> metrics : HTTP/8002  
gateway --> analysis : HTTP/8003
gateway --> alerts : HTTP/8004

auth --> mongodb
metrics --> postgres1
analysis --> postgres2
alerts --> redis

note right of gateway
  Enrutamiento dinámico
  /api/v1/{service}/{path}
end note

note bottom of mongodb
  Perfiles de usuario
  Credenciales
end note

note bottom of postgres1
  Métricas de salud
  Historial temporal
end note

note bottom of postgres2
  Análisis estadístico
  Reportes
end note

note bottom of redis
  Alertas en tiempo real
  Cache de notificaciones
end note

@enduml
```

### Puertos y Servicios

| Componente | Puerto | Tecnología | Base de Datos |
|------------|--------|------------|---------------|
| Frontend | 5000 | Flask | - |
| API Gateway | 8000 | FastAPI | - |
| Auth Service | 8001 | FastAPI | MongoDB:27017 |
| Metrics Service | 8002 | FastAPI | PostgreSQL:5432 |
| Analysis Service | 8003 | FastAPI | PostgreSQL:5433 |
| Alerts Service | 8004 | FastAPI | Redis:6379 |

## Decisiones de Diseño

### 1. Patrón de Arquitectura: Microservicios

**Por qué se eligió:**
- **Escalabilidad independiente**: Cada servicio puede escalar según su demanda específica
- **Desarrollo paralelo**: Equipos pueden trabajar independientemente en diferentes servicios
- **Tecnologías específicas**: Cada servicio puede usar la tecnología más adecuada
- **Tolerancia a fallos**: Un fallo en un servicio no afecta todo el sistema
- **Despliegue independiente**: Actualizaciones sin interrumpir todo el sistema

### 2. API Gateway Centralizado

**Por qué se implementó:**
- **Punto único de entrada**: Simplifica la comunicación desde el frontend
- **Enrutamiento dinámico**: Redirige peticiones automáticamente según el servicio
- **Gestión de CORS**: Configuración centralizada para acceso web
- **Abstracción de complejidad**: El frontend no necesita conocer endpoints específicos

```plantuml
@startuml gateway_pattern
!theme plain
skinparam backgroundColor #FAFAFA

actor "Cliente Web" as client
participant "API Gateway" as gateway
participant "Auth Service" as auth
participant "Metrics Service" as metrics

client -> gateway : POST /api/v1/auth/users
activate gateway
gateway -> auth : POST /users
activate auth
auth --> gateway : User Created
deactivate auth
gateway --> client : Response
deactivate gateway

client -> gateway : GET /api/v1/metrics/metrics/
activate gateway
gateway -> metrics : GET /api/v1/metrics/
activate metrics
metrics --> gateway : Metrics Data
deactivate metrics
gateway --> client : Response
deactivate gateway

note over gateway
  Enrutamiento genérico:
  /api/v1/{service}/{path}
  
  SERVICES = {
    "auth": "http://auth-service:8001",
    "metrics": "http://metrics-service:8002",
    ...
  }
end note
@enduml
```

### 3. Selección de Bases de Datos

Cada microservicio utiliza la base de datos más adecuada para su función específica:

#### MongoDB para Authentication Service
**Por qué MongoDB:**
- **Flexibilidad de esquema**: Perfiles de usuario pueden variar (usuarios vs profesionales médicos)
- **Escalabilidad horizontal**: Ideal para crecimiento de usuarios
- **Consultas complejas**: Búsquedas por email, username, filtros de tipo de usuario
- **JSON nativo**: Integración natural con FastAPI

#### PostgreSQL para Metrics y Analysis Services  
**Por qué PostgreSQL:**
- **ACID compliance**: Integridad de datos críticos de salud
- **Relaciones complejas**: Métricas relacionadas con usuarios, análisis históricos
- **Tipos de datos numéricos**: Precisión para valores médicos
- **Consultas analíticas**: Agregaciones, promedios, tendencias temporales

#### Redis para Alerts Service
**Por qué Redis:**
- **Velocidad**: Notificaciones en tiempo real
- **Expiración automática**: Alertas pueden tener TTL
- **Estructuras de datos**: Listas para cola de alertas, hashes para datos
- **Pub/Sub**: Potencial para notificaciones push futuras

## Microservicios

### 1. Authentication Service (Puerto 8001)

**Responsabilidades:**
- Registro y autenticación de usuarios
- Gestión de perfiles (usuarios regulares y profesionales médicos)
- Almacenamiento seguro de credenciales

**Tecnologías:**
- FastAPI + Pydantic para validación
- PyMongo para MongoDB
- Modelos: User, UserCreate

```plantuml
@startuml auth_service_flow
!theme plain
skinparam backgroundColor #FAFAFA

participant "Frontend" as frontend
participant "API Gateway" as gateway
participant "Auth Service" as auth
database "MongoDB" as mongodb

== Registro de Usuario ==
frontend -> gateway : POST /api/v1/auth/users\n{username, email, password, full_name, is_medical_professional}
activate gateway
gateway -> auth : POST /users
activate auth

auth -> mongodb : Verificar usuario existente
mongodb --> auth : Usuario no existe

auth -> mongodb : Insertar nuevo usuario
mongodb --> auth : Usuario creado

auth --> gateway : User{username, email, full_name, is_medical_professional}
deactivate auth
gateway --> frontend : Usuario registrado
deactivate gateway

== Consulta de Usuario ==
frontend -> gateway : GET /api/v1/auth/users/{username}
activate gateway
gateway -> auth : GET /users/{username}
activate auth

auth -> mongodb : find_one({"username": username})
mongodb --> auth : Datos del usuario

auth --> gateway : User object
deactivate auth
gateway --> frontend : Datos del usuario
deactivate gateway

note over auth, mongodb
  Modelo de datos en MongoDB:
  {
    "username": "string",
    "email": "string",
    "full_name": "string",
    "is_medical_professional": "boolean",
    "password_hash": "string"
  }
end note
@enduml
```

### 2. Metrics Service (Puerto 8002)

**Responsabilidades:**
- Almacenamiento de métricas de salud
- Validación de rangos médicos
- Consulta histórica de datos

**Tecnologías:**
- FastAPI + SQLAlchemy ORM
- PostgreSQL para persistencia
- Validaciones con Pydantic Field

```plantuml
@startuml metrics_service_model
!theme plain
skinparam backgroundColor #FAFAFA

class Metrics {
  +id: Integer (PK)
  +systolic_pressure: Integer (50-250)
  +diastolic_pressure: Integer (30-150)
  +heart_rate: Integer (30-220)
  +weight: Float (>0)
  +created_at: DateTime
}

class MetricsCreate {
  +systolic_pressure: int
  +diastolic_pressure: int
  +heart_rate: Optional[int]
  +weight: Optional[float]
}

class MetricsRead {
  +id: int
  +systolic_pressure: int
  +diastolic_pressure: int
  +heart_rate: Optional[int]
  +weight: Optional[float]
  +created_at: datetime
}

note right of Metrics
  Validaciones de Pydantic:
  - Presión sistólica: 50-250 mmHg
  - Presión diastólica: 30-150 mmHg  
  - Ritmo cardíaco: 30-220 bpm
  - Peso: > 0 kg
end note

MetricsCreate --> Metrics : creates
Metrics --> MetricsRead : returns
@enduml
```

**Endpoints:**
- `POST /api/v1/metrics/` - Crear nueva métrica
- `GET /api/v1/metrics/` - Listar métricas (paginado)
- `GET /api/v1/metrics/{id}` - Obtener métrica específica

### 3. Analysis Service (Puerto 8003)

**Responsabilidades:**
- Procesamiento estadístico de métricas
- Generación de reportes y tendencias
- Cálculos de promedios y análisis temporal

**Implementación:**
- SQLAlchemy con PostgreSQL independiente
- Análisis automático cuando se generan métricas
- Almacenamiento de resultados para consulta rápida

```plantuml
@startuml analysis_service_flow
!theme plain
skinparam backgroundColor #FAFAFA

participant "Frontend" as frontend  
participant "Metrics Service" as metrics
participant "Analysis Service" as analysis
database "Metrics DB" as metricsdb
database "Analysis DB" as analysisdb

== Flujo de Análisis Automático ==
frontend -> metrics : POST nueva métrica
activate metrics
metrics -> metricsdb : Guardar métrica
metricsdb --> metrics : Métrica guardada

metrics -> analysis : Trigger análisis
deactivate metrics
activate analysis

analysis -> metricsdb : Consultar métricas históricas
metricsdb --> analysis : Datos históricos

analysis -> analysis : Calcular promedios\ny estadísticas
analysis -> analysisdb : Guardar análisis
analysisdb --> analysis : Análisis guardado

note over analysis
  Análisis generado:
  - avg_systolic
  - avg_diastolic  
  - avg_heart_rate
  - avg_weight
  - analysis_date
end note

deactivate analysis

== Consulta de Análisis ==
frontend -> analysis : GET /api/v1/analysis/
activate analysis
analysis -> analysisdb : Obtener análisis
analysisdb --> analysis : Lista de análisis
analysis --> frontend : Datos de análisis
deactivate analysis
@enduml
```

### 4. Alerts Service (Puerto 8004)

**Responsabilidades:**
- Generación de alertas basadas en umbrales
- Gestión de notificaciones por prioridad
- Seguimiento de alertas leídas/no leídas

**Tecnologías:**
- Redis para almacenamiento rápido
- Sistema de prioridades (low, medium, high, critical)
- Estructura de datos eficiente con hashes y listas

```plantuml
@startuml alerts_service_data
!theme plain
skinparam backgroundColor #FAFAFA

package "Redis Data Structure" {
  rectangle "Hash: alert:timestamp" as hash {
    rectangle "id: alert:timestamp"
    rectangle "title: string"  
    rectangle "message: string"
    rectangle "priority: low|medium|high|critical"
    rectangle "created_at: ISO datetime"
    rectangle "is_read: True|False"
  }
  
  rectangle "List: alerts:list" as list {
    rectangle "alert:1693234567.123"
    rectangle "alert:1693234589.456"  
    rectangle "alert:1693234601.789"
    rectangle "..."
  }
}

note right of hash
  Cada alerta se almacena
  como un hash en Redis
  con clave única basada
  en timestamp
end note

note right of list
  Lista ordenada de IDs
  de alertas para
  consulta rápida
end note

hash --> list : ID referenciado
@enduml
```

**Flujo de Alertas Automáticas:**

```plantuml
@startuml alert_trigger_flow
!theme plain
skinparam backgroundColor #FAFAFA

participant "Frontend" as frontend
participant "Metrics Service" as metrics
participant "Alerts Service" as alerts
database "Redis" as redis

frontend -> metrics : POST nueva métrica\n{systolic: 150, diastolic: 95}
activate metrics

alt Presión alta detectada
  metrics -> alerts : POST alerta automática
  activate alerts
  
  alerts -> redis : Crear hash de alerta
  redis --> alerts : Hash creado
  
  alerts -> redis : Agregar ID a lista
  redis --> alerts : ID agregado
  
  alerts --> metrics : Alerta creada
  deactivate alerts
end

metrics --> frontend : Métrica guardada + alerta generada
deactivate metrics

note over alerts
  Lógica de umbral:
  if (systolic > 140 OR diastolic > 90):
    crear_alerta_presion_alta()
end note
@enduml
```

## Bases de Datos

### Esquemas y Justificación

#### 1. MongoDB (Authentication)

```plantuml
@startuml mongodb_schema
!theme plain
skinparam backgroundColor #FAFAFA

package "auth_db (MongoDB)" {
  rectangle "Collection: users" as users {
    rectangle "_id: ObjectId"
    rectangle "username: String (unique)"
    rectangle "email: String (unique)"
    rectangle "password_hash: String"
    rectangle "full_name: String"
    rectangle "is_medical_professional: Boolean"
    rectangle "created_at: DateTime"
  }
}

note right of users
  Índices:
  - username (unique)
  - email (unique)
  
  Flexibilidad para agregar:
  - especialidad médica
  - certificaciones
  - preferencias de usuario
end note
@enduml
```

**Ventajas de MongoDB:**
- Esquema flexible para diferentes tipos de usuarios
- Escalabilidad horizontal nativa
- Consultas complejas con agregación
- JSON nativo compatible con FastAPI

#### 2. PostgreSQL (Metrics)

```plantuml
@startuml postgresql_metrics_schema
!theme plain
skinparam backgroundColor #FAFAFA

package "metrics_db (PostgreSQL)" {
  table "metrics" {
    primary_key(id) INTEGER
    --
    systolic_pressure INTEGER
    diastolic_pressure INTEGER  
    heart_rate INTEGER
    weight FLOAT
    created_at TIMESTAMP
  }
}

note right of metrics
  Restricciones:
  - systolic_pressure: 50-250
  - diastolic_pressure: 30-150
  - heart_rate: 30-220
  - weight: > 0
  
  Índices:
  - created_at (consultas temporales)
  - pressure values (alertas)
end note
@enduml
```

#### 3. PostgreSQL (Analysis)

```plantuml
@startuml postgresql_analysis_schema  
!theme plain
skinparam backgroundColor #FAFAFA

package "analisis_db (PostgreSQL)" {
  table "metrics_analysis" {
    primary_key(id) INTEGER
    --
    avg_systolic FLOAT
    avg_diastolic FLOAT
    avg_heart_rate FLOAT
    avg_weight FLOAT
    analysis_date TIMESTAMP
  }
}

note right of metrics_analysis
  Datos pre-calculados para:
  - Dashboards rápidos
  - Reportes históricos
  - Tendencias temporales
  
  Trigger para análisis automático
  cuando se insertan métricas
end note
@enduml
```

#### 4. Redis (Alerts)

```plantuml
@startuml redis_schema
!theme plain
skinparam backgroundColor #FAFAFA

package "Redis Data Types" {
  rectangle "HASH" as hash_type {
    rectangle "alert:{timestamp}" as alert_hash
    rectangle "Campos:" as fields
    rectangle "- id, title, message"
    rectangle "- priority, created_at"  
    rectangle "- is_read"
  }
  
  rectangle "LIST" as list_type {
    rectangle "alerts:list" as alert_list
    rectangle "Orden cronológico:" as order
    rectangle "- alert:newest"
    rectangle "- alert:older"
    rectangle "- alert:oldest"
  }
}

note bottom of hash_type
  HSET alert:123456789 
  title "Presión Alta"
  priority "high"
end note

note bottom of list_type
  LPUSH alerts:list alert:123456789
  LRANGE alerts:list 0 9 (últimas 10)
end note
@enduml
```

## Flujo de Datos

### Flujo Principal de Usuario

```plantuml
@startuml main_user_flow
!theme plain
skinparam backgroundColor #FAFAFA
skinparam sequenceArrowThickness 2

actor "Usuario" as user
participant "Frontend\n(Flask)" as frontend
participant "API Gateway\n(FastAPI)" as gateway
participant "Auth Service" as auth
participant "Metrics Service" as metrics
participant "Analysis Service" as analysis  
participant "Alerts Service" as alerts

== Registro e Inicio de Sesión ==
user -> frontend : Accede al sistema
frontend -> gateway : POST /api/v1/auth/users (registro)
gateway -> auth : Crear usuario
auth --> gateway : Usuario creado
gateway --> frontend : Confirmación
frontend --> user : Dashboard disponible

== Registro de Métricas de Salud ==
user -> frontend : Ingresa métricas\n(presión, ritmo, peso)
frontend -> gateway : POST /api/v1/metrics/metrics/
gateway -> metrics : Guardar métricas
metrics --> gateway : Métricas guardadas

== Análisis Automático ==
frontend -> gateway : POST /api/v1/analisis/analysis/generate
gateway -> analysis : Generar análisis
analysis --> gateway : Análisis creado

== Generación de Alertas ==
alt Métricas fuera de rango normal
  frontend -> gateway : POST /api/v1/alerts/alerts/
  gateway -> alerts : Crear alerta crítica
  alerts --> gateway : Alerta generada
end

== Visualización en Dashboard ==
frontend -> gateway : GET métricas, análisis, alertas
gateway -> metrics : Obtener historial
gateway -> analysis : Obtener análisis
gateway -> alerts : Obtener alertas activas

metrics --> gateway : Datos históricos
analysis --> gateway : Estadísticas
alerts --> gateway : Alertas pendientes

gateway --> frontend : Datos consolidados
frontend --> user : Dashboard completo

note over user, alerts
  Flujo completo de monitoreo de salud:
  1. Usuario registra métricas
  2. Sistema analiza automáticamente  
  3. Genera alertas si es necesario
  4. Presenta información consolidada
end note
@enduml
```

### Flujo de Comunicación entre Microservicios

```plantuml
@startuml microservices_communication
!theme plain
skinparam backgroundColor #FAFAFA

rectangle "API Gateway" as gateway #FFF2CC
rectangle "Auth Service" as auth #D5E8D4
rectangle "Metrics Service" as metrics #FFE6CC
rectangle "Analysis Service" as analysis #F8CECC  
rectangle "Alerts Service" as alerts #E1D5E7

gateway <--> auth : HTTP/REST\nAutenticación
gateway <--> metrics : HTTP/REST\nMétricas de salud
gateway <--> analysis : HTTP/REST\nAnálisis estadístico
gateway <--> alerts : HTTP/REST\nNotificaciones

note as N1
  Comunicación síncrona vía HTTP
  Formato JSON para intercambio de datos
  Endpoints REST estándar
end note

note as N2
  Patrón de descubrimiento de servicios
  mediante variables de entorno:
  - AUTH_SERVICE_URL
  - METRICS_SERVICE_URL  
  - ANALISIS_SERVICE_URL
  - ALERTS_SERVICE_URL
end note

N1 .. gateway
N2 .. gateway
@enduml
```

## Despliegue y Configuración

### Docker Compose Architecture

```plantuml
@startuml docker_architecture
!theme plain
skinparam backgroundColor #FAFAFA

package "Docker Network" {
  
  package "Application Layer" {
    component "frontend:5000" as frontend
    component "api-gateway:8000" as gateway
  }
  
  package "Service Layer" {
    component "auth-service:8001" as auth
    component "metrics-service:8002" as metrics
    component "analisis-service:8003" as analysis
    component "alerts-service:8004" as alerts
  }
  
  package "Database Layer" {
    database "auth-db:27017\n(MongoDB)" as authdb
    database "metrics-db:5432\n(PostgreSQL)" as metricsdb
    database "analisis-db:5433\n(PostgreSQL)" as analysisdb
    database "alerts-db:6379\n(Redis)" as alertsdb
  }
}

' Application connections
frontend --> gateway : HTTP

' Gateway to services
gateway --> auth
gateway --> metrics  
gateway --> analysis
gateway --> alerts

' Services to databases
auth --> authdb
metrics --> metricsdb
analysis --> analysisdb
alerts --> alertsdb

' Dependencies
gateway ..> auth : depends_on
gateway ..> metrics : depends_on
gateway ..> analysis : depends_on
gateway ..> alerts : depends_on

auth ..> authdb : depends_on
metrics ..> metricsdb : depends_on
analysis ..> analysisdb : depends_on
alerts ..> alertsdb : depends_on

note top of "Application Layer"
  Capa de presentación
  accesible desde exterior
end note

note top of "Service Layer"  
  Microservicios de negocio
  comunicación interna
end note

note top of "Database Layer"
  Persistencia especializada
  por tipo de datos
end note
@enduml
```

### Variables de Entorno y Configuración

```plantuml
@startuml environment_config
!theme plain
skinparam backgroundColor #FAFAFA

package "Environment Configuration" {
  
  rectangle "General Config" as general {
    rectangle "API_GATEWAY_URL=http://api-gateway:8000"
  }
  
  rectangle "Authentication Service" as auth_env {
    rectangle "AUTH_SERVICE_URL=http://auth-service:8001"
    rectangle "AUTH_DATABASE_URL=mongodb://auth-db:27017/auth_db"
  }
  
  rectangle "Metrics Service" as metrics_env {
    rectangle "METRICS_SERVICE_URL=http://metrics-service:8002"
    rectangle "POSTGRES_USER=user"
    rectangle "POSTGRES_PASSWORD=password"  
    rectangle "POSTGRES_DB=metrics_db"
    rectangle "METRICS_DATABASE_URL=postgresql://user:password@metrics-db:5432/metrics_db"
  }
  
  rectangle "Analysis Service" as analysis_env {
    rectangle "ANALISIS_SERVICE_URL=http://analisis-service:8003"
    rectangle "ANALISIS_DATABASE_URL=postgresql://user:password@analisis-db:5432/analisis_db"
  }
  
  rectangle "Alerts Service" as alerts_env {
    rectangle "ALERTS_SERVICE_URL=http://alerts-service:8004"  
    rectangle "ALERTS_DATABASE_URL=redis://alerts-db:6379"
  }
}

note bottom of general
  Frontend y Gateway
  usan esta configuración
  para comunicación
end note

note bottom of auth_env
  MongoDB connection
  para perfiles de usuario
end note

note bottom of metrics_env
  PostgreSQL connection
  para datos de salud
end note

note bottom of analysis_env
  PostgreSQL independiente
  para análisis estadístico
end note

note bottom of alerts_env
  Redis para notificaciones
  en tiempo real
end note
@enduml
```

### Comandos de Despliegue

```bash
# Construcción y inicio de todos los servicios
docker-compose up --build

# Inicio en segundo plano
docker-compose up -d

# Detener todos los servicios
docker-compose down

# Ver logs de un servicio específico
docker-compose logs auth-service
docker-compose logs metrics-service
```

### Health Checks y Monitoreo

```plantuml
@startuml health_monitoring
!theme plain
skinparam backgroundColor #FAFAFA

actor "DevOps" as devops
participant "Docker Compose" as docker
participant "PostgreSQL" as postgres
participant "Services" as services

== Health Check Flow ==
devops -> docker : docker-compose ps
docker -> postgres : pg_isready -U user -d metrics_db
postgres --> docker : ✓ Database ready

docker -> services : GET /health endpoint
services --> docker : {"status": "ok"}

docker --> devops : All services healthy

note over postgres
  Health check config:
  test: ["CMD-SHELL", "pg_isready -U user -d metrics_db"]
  interval: 2s
  retries: 10
end note

note over services
  Each service provides:
  GET /health
  Returns: {"status": "ok"}
end note
@enduml
```

## Conclusiones

El Sistema de Monitoreo de Salud implementa una arquitectura de microservicios robusta que:

### Ventajas Implementadas:
1. **Separación de responsabilidades**: Cada servicio tiene una función específica y bien definida
2. **Escalabilidad independiente**: Los servicios pueden escalar según demanda
3. **Bases de datos especializadas**: Cada tipo de dato usa la tecnología más adecuada
4. **Tolerancia a fallos**: El fallo de un servicio no compromete todo el sistema
5. **Desarrollo paralelo**: Equipos pueden trabajar independientemente

### Decisiones Arquitectónicas Clave:
- **API Gateway centralizado** para simplificar comunicación
- **MongoDB** para flexibilidad en perfiles de usuario
- **PostgreSQL** para integridad de datos médicos críticos
- **Redis** para notificaciones en tiempo real
- **Docker Compose** for facilitar despliegue y desarrollo

### Escalabilidad Futura:
- Implementación de autenticación JWT
- Integración con sistemas médicos externos
- Análisis predictivo con Machine Learning
- Notificaciones push en tiempo real
- Escalado automático basado en carga

Esta arquitectura proporciona una base sólida para el crecimiento y evolución del sistema de monitoreo de salud.