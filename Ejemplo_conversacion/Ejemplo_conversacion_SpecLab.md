# Ejemplo de conversación con SpecLab — compartiendoapuntes

## PRD

> **🤖 SpecLab**
>
> Soy SpecLab. Cuéntame qué aplicación quieres crear.

> **👤 Usuario**
>
> Quiero hacer una aplicación web llamada "compartiendoapuntes" que permita a grupos de estudiantes compartir sus apuntes y materiales de clases en una plataforma única. Cada grupo será creado por un usuario que tendrá permisos de administración de ese grupo y que podrá invitar a otros usuarios previamente registrados en "compartiendoapuntes.com" por medio de un enlace de invitación.

> **🤖 SpecLab**
>
> ¿Qué modalidad y formato para compartir materiales y apuntes debe contemplar el alcance del MVP?

> **👤 Usuario**
>
> Subida y almacenamiento directo de archivos (PDF, imágenes, documentos de texto) organizados por carpetas o asignaturas dentro de cada grupo.

> **🤖 SpecLab**
>
> ¿Qué nivel de permisos y moderación tendrán los miembros invitados para gestionar y subir materiales dentro de un grupo?

> **👤 Usuario**
>
> A) Colaborativo estándar: Cualquier miembro puede subir archivos y crear carpetas; solo el autor del archivo o el administrador del grupo pueden editarlos o eliminarlos.

> **🤖 SpecLab**
>
> ¿Qué nivel de interacción y colaboración se incluirá en torno a los materiales compartidos para el MVP?

> **👤 Usuario**
>
> Cada grupo tendrá un chat donde podrán conversar y resolver sus dudas. El chat es privado y solo pueden comentar los integrantes del grupo

> **🤖 SpecLab**
>
> ¿Cómo funcionará el acceso a un grupo cuando un usuario utiliza el enlace de invitación?

> **👤 Usuario**
>
> A: Acceso directo: Cualquier usuario registrado que haga clic en el enlace se une de inmediato al grupo sin requerir aprobación adicional.

> **🤖 SpecLab**
>
> ¿Cuál será la política de visibilidad y descubrimiento de los grupos dentro de la plataforma para el MVP?

> **👤 Usuario**
>
> Configurable por el creador: el administrador decide al crear el grupo si este es público (visible en un buscador/directorio) o privado (oculto y solo accesible por enlace).

> **🤖 SpecLab**
>
> ¿Qué restricciones de tamaño o cuota de almacenamiento se aplicarán a la subida de archivos dentro de los grupos para el MVP?

> **👤 Usuario**
>
> Cuota fija de almacenamiento por grupo (ej. 1 GB máximo acumulado por grupo) con bloqueo de subidas al alcanzar el límite.

> **🤖 SpecLab**
>
> ¿Qué métodos de registro e inicio de sesión estarán disponibles para los usuarios en el MVP?

> **👤 Usuario**
>
> Registro tradicional con correo y contraseña junto con inicio de sesión rápido con Google (Google Sign-In).

> **🤖 SpecLab**
>
> ¿Qué sistema de notificaciones o alertas se implementará en el MVP para avisar sobre nuevos mensajes en el chat o archivos subidos?

> **👤 Usuario**
>
> Notificaciones in-app: un indicador visual (campana o badge) que muestra novedades no leídas dentro de la plataforma.

> **🤖 SpecLab**
>
> Resumen de la etapa PRD para 'compartiendoapuntes':
>
> Confirmado:
>
> Usuarios y Roles: Estudiantes registrados en la plataforma. Rol de Administrador de grupo (creador) y rol de Miembro invitado.
> Autenticación: Registro e inicio de sesión tradicional (correo y contraseña) e integración con Google Sign-In.
> Creación y Visibilidad de Grupos: Creados por cualquier usuario. Visibilidad configurable al crear: público (aparece en directorio/buscador) o privado (oculto, accesible solo por enlace de invitación directo sin aprobación requerida).
> Gestión de Materiales: Subida y almacenamiento de archivos (PDF, imágenes, documentos de texto) organizados por carpetas o asignaturas. Esquema colaborativo: cualquier miembro puede subir y crear carpetas; solo el autor o el administrador del grupo pueden editar o eliminar el archivo.
> Almacenamiento y Límites: Cuota fija por grupo (1 GB acumulado máximo), con bloqueo de subidas al agotarse el espacio.
> Comunicación: Chat grupal privado integrado exclusivamente para los integrantes de cada grupo.
> Notificaciones: Sistema in-app con indicadores visuales (badge/campana) para nuevos archivos y mensajes no leídos.
> Pendiente / Supuestos a definir en la etapa técnica:
>
> Política de retención de archivos y protocolo ante eliminación de un grupo o baja del administrador (transferencia de propiedad).
> Tipos de archivo y extensiones MIME permitidas de forma estricta (validación de seguridad).
> Mecanismo de persistencia y transporte para el chat grupal (WebSockets / Server-Sent Events / Polling).

> **🤖 SpecLab**
>
> He generado `PRD.md`.

> **👤 Usuario**
>
> vamos ahora a definir el documento técnico

> **🤖 SpecLab**
>
> La etapa de PRD ha quedado completada con todos los aspectos clave del MVP definidos y validados:
>
> Confirmado:
>
> Autenticación: Registro e inicio de sesión tradicional (correo/contraseña) y Google Sign-In.
> Gestión de grupos: Creación de grupos con visibilidad configurable (públicos en directorio/buscador o privados ocultos), asignando al creador el rol de administrador.
> Invitaciones: Acceso directo mediante enlace único de invitación para usuarios registrados.
> Almacenamiento y archivos: Subida y organización en carpetas de PDFs, imágenes y documentos de texto con una cuota límite estricta de 1 GB por grupo.
> Permisos y moderación: Esquema colaborativo donde cualquier miembro puede subir archivos y crear carpetas; solo el autor o el administrador del grupo pueden editar o eliminar archivos.
> Comunicación: Canal de chat exclusivo y privado para los miembros de cada grupo con historial persistente.
> Notificaciones: Sistema in-app con badges o indicadores visuales para alertar sobre nuevos mensajes y archivos cargados.
> Pendiente:
>
> Pasar a la etapa del Documento Técnico para definir arquitectura, stack tecnológico, modelo de datos y contratos de API.

## Documento técnico

> **🤖 SpecLab**
>
> ¿Qué stack tecnológico principal y arquitectura base prefieres para el desarrollo de la plataforma?

> **👤 Usuario**
>
> Framework FullStack con React, Node.js y bases de datos PostgreSQL y almacenamiento de archivos MinIO

> **🤖 SpecLab**
>
> ¿Qué mecanismo prefieres implementar para la comunicación en tiempo real del chat grupal y las notificaciones in-app?

> **👤 Usuario**
>
> WebSockets con Socket.io en Node.js para mensajería bidireccional y entrega inmediata de eventos y notificaciones

> **🤖 SpecLab**
>
> ¿Qué estrategia técnica prefieres para la subida de archivos y el control del límite de cuota (1 GB) hacia MinIO?

> **👤 Usuario**
>
> Generación de URLs prefirmadas (Presigned URLs) en el backend tras validar la cuota en PostgreSQL, permitiendo la carga directa del cliente a MinIO y reduciendo la carga en Node.js

> **🤖 SpecLab**
>
> ¿Qué estrategia y mecanismos prefieres para implementar la autenticación (email/contraseña y Google Sign-In) y la persistencia de sesión?

> **👤 Usuario**
>
> Tokens JWT (Access Token de corta duración y Refresh Token almacenado en cookie HttpOnly segura) junto con Passport.js o flujo OAuth 2.0 nativo de Google

> **🤖 SpecLab**
>
> ¿Qué estrategia de infraestructura, empaquetado y despliegue prefieres para alojar los servicios del sistema (Node.js, React, PostgreSQL y MinIO)?

> **👤 Usuario**
>
> Contenedores Docker orquestados con Docker Compose en un servidor VPS o cloud (DigitalOcean, AWS, Hetzner), facilitando paridad entre entornos de desarrollo y producción.

> **🤖 SpecLab**
>
> Decisiones confirmadas:
>
> Stack principal: Frontend en React, Backend en Node.js, Base de datos relacional PostgreSQL y almacenamiento de objetos S3-compatible mediante MinIO.
> Comunicación en tiempo real: WebSockets mediante Socket.io en Node.js para la entrega instantánea de mensajes de chat grupal y notificaciones in-app.
> Gestión de archivos y cuota: Generación de URLs prefirmadas (Presigned URLs) en el backend previa validación del cupo máximo de 1 GB por grupo en PostgreSQL, permitiendo carga directa del cliente a MinIO.
> Autenticación y sesiones: Flujo híbrido con JWT (Access Token de corta duración y Refresh Token almacenado en cookie segura HttpOnly) integrando Google OAuth 2.0 y credenciales por email/contraseña.
> Infraestructura y despliegue: Contenedorización con Docker y orquestación con Docker Compose en servidor VPS/Cloud para todos los servicios (React, Node.js, PostgreSQL, MinIO).
> Decisiones pendientes / supuestos:
>
> Selección específica del ORM o query builder (e.g., Prisma, Drizzle, TypeORM o pg/Kysely).
> Estrategia de backups periódicos automatizados para el volumen de PostgreSQL y MinIO.
> Uso de proxy inverso / balanceador (e.g., NGINX, Traefik o Caddy) para terminación TLS/SSL y gestión de certificados (Let's Encrypt).

> **🤖 SpecLab**
>
> He generado `docu_tech.md`.
