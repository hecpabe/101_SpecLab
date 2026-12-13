# Documento técnico

## 1. Contexto y restricciones

compartiendoapuntes es una plataforma web para que estudiantes compartan y organicen apuntes en grupos con visibilidad publica o privada, chat grupal, notificaciones in-app y limite de almacenamiento de 1 GB por grupo. El sistema debe operar bajo una arquitectura de interfaz y API separadas, utilizando contenedores Docker orquestados con Docker Compose para despliegue en servidor VPS o cloud. Se restringe la carga de trabajo en el servidor de aplicaciones delegando la subida directa de archivos a almacenamiento de objetos mediante URLs prefirmadas una vez verificada la cuota en base de datos.

## 2. Tecnologías seleccionadas

### React

**Estado:** confirmada.

**Función:** Capa de interfaz de usuario interactiva para gestion de carpetas, visualizacion de apuntes, mensajeria de chat y recepcion de notificaciones.

**Justificación:** Permite estructurar componentes reutilizables con gestion de estado y actualizacion reactiva ante eventos frecuentes en cliente, manteniendo la interfaz desacoplada de la logica del servidor.

### Node.js

**Estado:** confirmada.

**Función:** Servidor de aplicaciones y backend de API para autenticacion, autorizacion de accesos, logica de grupos, emision de URLs prefirmadas y gestion de sockets.

**Justificación:** Centraliza la exposicion de contratos de API REST, gestiona la sesion con tokens y aloja el servidor de WebSockets para coordinacion en tiempo real.

### PostgreSQL

**Estado:** confirmada.

**Función:** Base de datos relacional para usuarios, pertenencia a grupos, estructura de carpetas, metadatos de archivos, mensajes y calculo de cuota de almacenamiento.

**Justificación:** Actua como fuente de referencia transaccional y consistente para validar permisos, membresias y el limite acumulado de 1 GB antes de permitir cargas de archivos.

### MinIO

**Estado:** confirmada.

**Función:** Almacenamiento de objetos compatible con API S3 para archivos academicos (PDF, imagenes y documentos).

**Justificación:** Permite almacenar documentos desacoplados del sistema de archivos del backend y soporta recepcion directa de archivos desde el cliente mediante URLs prefirmadas.

### Socket.io

**Estado:** confirmada.

**Función:** Gestion de canales bidireccionales por WebSockets para el chat interno y envio de alertas in-app.

**Justificación:** Provee comunicacion en tiempo real y gestion de salas por grupo para la distribucion instantanea de mensajes e indicadores de actividad.

### JWT y cookies HttpOnly con Google OAuth 2.0

**Estado:** confirmada.

**Función:** Mecanismo de autenticacion con credenciales locales o Google Sign-In, emitiendo Access Tokens de corta duracion y Refresh Tokens seguros.

**Justificación:** Resuelve la autenticacion hibrida protegiendo la persistencia de sesion en el cliente frente a accesos no autorizados sin exponer secretos.

### Docker y Docker Compose

**Estado:** confirmada.

**Función:** Empaquetado en contenedores y orquestacion de servicios (React, Node.js, PostgreSQL y MinIO) en VPS o entorno cloud.

**Justificación:** Garantiza paridad entre entornos de desarrollo y produccion, aislando dependencias y simplificando el despliegue del conjunto de servicios.

### ORM o Query Builder (e.g., Prisma, Drizzle, TypeORM o pg/Kysely)

**Estado:** pendiente.

**Función:** Capa de acceso y modelado de datos sobre PostgreSQL.

**Justificación:** Necesario para tipado y operaciones sobre la base de datos relacional, pero su seleccion especifica no ha sido formalizada.

### Proxy inverso (NGINX, Traefik o Caddy)

**Estado:** pendiente.

**Función:** Terminacion TLS/SSL, gestion de certificados Let's Encrypt y enrutamiento perimetral hacia contenedores.

**Justificación:** Requerido para exposicion segura a internet de servicios web y sockets, pendiente de eleccion final de herramienta.

## 3. Organización e integración de componentes

La arquitectura sigue el patron de interfaz y API separadas. React gestiona la vista de usuario y se comunica con la API de Node.js mediante llamadas HTTP para operaciones CRUD de grupos, carpetas y autenticacion. Node.js valida la identidad mediante JWT y comprueba en PostgreSQL que el grupo no exceda la cuota de 1 GB antes de generar una Presigned URL de MinIO; con dicha URL, el cliente React realiza la carga directa a MinIO sin saturar el backend. En paralelo, Socket.io mantiene una conexion bidireccional sobre WebSockets entre el navegador y Node.js para transmitir eventos de chat y senales de notificaciones in-app organizadas por identificador de grupo. Toda la infraestructura se ejecuta en servicios desacoplados definidos en Docker Compose.

## 4. Reglas de desarrollo

- El servidor debe validar de forma estricta las entradas, permisos y la cuota de almacenamiento disponible antes de autorizar cualquier operacion, sin confiar en validaciones exclusivas de la interfaz React.
- Las credenciales privadas, secretos de JWT y claves de acceso de MinIO no deben exponerse en el codigo enviado al navegador del cliente.
- Las llamadas de subida a MinIO deben realizarse mediante URLs prefirmadas generadas tras verificar que el archivo a subir no exceda el cupo maximo de 1 GB por grupo.
- El renderizado de componentes en React debe mantenerse sin efectos secundarios directos sobre props o estado, manejando explicitamente estados de carga, error y respuestas vacias.
- La comunicacion y contratos entre cliente y API deben definir identificadores, politicas de error consistentes y tratamiento de desconexiones o reintentos.
- Cada componente debe mantener una responsabilidad delimitada asignando una unica fuente de referencia para cada dato y documentando decisiones clave mediante registros de decision arquitectonica (ADR).

## 5. Fuentes y decisiones pendientes

- **03_frontend/react.md:** Guia de adopcion de React para interfaces interactivas, separacion de presentacion y servicios, reglas de estado y obligacion de validar permisos en el backend protegiendo credenciales.
- **10_seleccion_e_integracion/combinaciones_tecnologicas_y_criterios_de_integracion.md:** Criterios para la integracion de interfaz y API separadas, gestion de dependencias operativas, definicion de contratos claros y adopcion de registros ADR.
- **10_seleccion_e_integracion/requisitos_no_funcionales_y_decisiones_tecnicas.md:** Directrices para documentar requisitos no funcionales, compromisos de diseno, balance entre calidad y coste operativo, e identificacion formal de decisiones pendientes.

**Decisiones pendientes**

- Seleccion del ORM o query builder especifico para Node.js y PostgreSQL (evaluar entre Prisma, Drizzle, TypeORM o pg/Kysely).
- Definicion e implementacion de la estrategia de copias de seguridad (backups) periodicas y automatizadas para los volumenes persistentes de PostgreSQL y MinIO.
- Eleccion y configuracion del proxy inverso / balanceador de carga perimetral (NGINX, Traefik o Caddy) encargado de la terminacion TLS/SSL y renovacion de certificados Let's Encrypt.
- Definicion formal de politicas de reintentos, tiempos de expiracion y mecanismo de confirmacion tras completar la subida directa a MinIO con URL prefirmada.
