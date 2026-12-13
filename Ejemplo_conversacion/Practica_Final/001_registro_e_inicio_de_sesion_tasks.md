# Tareas · HU-01 · Registro e inicio de sesión

[Especificación](001_registro_e_inicio_de_sesion_spec.md) · [Plan](001_registro_e_inicio_de_sesion_plan.md)

## Fase 1 · Preparación y modelo de datos

- [ ] T001 [HU-01] Crear script de migración SQL en PostgreSQL para tablas de usuarios y sesiones, configurando campos de correo único, hash de contraseña y google_id.
  - Requisitos: RF-001, RF-005
  - Depende de: ninguna
  - Verificación: Ejecutar la migración en la base de datos PostgreSQL y comprobar que las tablas usuarios y sesiones se crean con sus índices y restricciones de unicidad.

- [ ] T002 [HU-01] Configurar variables de entorno y módulos de seguridad en Node.js para hashing con Argon2id, generación de tokens JWT y cliente de Google Auth Library.
  - Requisitos: RF-002, RF-004, RF-007
  - Depende de: T001
  - Verificación: Verificar mediante un script de arranque que los módulos criptográficos y de OAuth cargan correctamente las credenciales sin errores de entorno.

## Fase 2 · Implementación de API backend y seguridad de tokens

- [ ] T003 [HU-01] Implementar endpoint POST /api/auth/register en Node.js validando la robustez de la contraseña, registrando al usuario y emitiendo cookies HttpOnly de sesión para acceso inmediato.
  - Requisitos: RF-001, RF-002, RF-003, RF-007
  - Depende de: T002
  - Verificación: Enviar una solicitud de registro válida al endpoint y confirmar la creación del usuario en PostgreSQL, la recepción de cookies HttpOnly y la ausencia de pasos de activación previa.

- [ ] T004 [HU-01] Implementar endpoint POST /api/auth/login en Node.js con comprobación de credenciales con Argon2id, respuesta de error genérico 'Correo o contraseña incorrectos' y emisión de cookies HttpOnly.
  - Requisitos: RF-001, RF-006, RF-007
  - Depende de: T003
  - Verificación: Probar autenticación con credenciales válidas confirmando emisión de cookies de sesión, y verificar que credenciales erróneas devuelven código 401 con el mensaje genérico exacto.

- [ ] T005 [HU-01] Implementar endpoint POST /api/auth/google en Node.js para validar tokens de Google OAuth, vincular automáticamente cuentas con correos coincidentes y emitir cookies de sesión.
  - Requisitos: RF-004, RF-005, RF-007
  - Depende de: T004
  - Verificación: Enviar tokens de Google simulando usuario nuevo y usuario existente con el mismo correo, comprobando la vinculación de google_id y la emisión de tokens en cookies HttpOnly.

## Fase 3 · Implementación de interfaz React y gestión de contexto

- [ ] T006 [HU-01] Crear componentes de formulario LoginForm y RegisterForm en React con validación visual de campos, reglas de contraseña segura y visualización de errores genéricos de autenticación.
  - Requisitos: RF-001, RF-002, RF-006
  - Depende de: T005
  - Verificación: Interactuar con los formularios en el navegador comprobando el bloqueo ante contraseñas que no cumplan requisitos y el renderizado del mensaje 'Correo o contraseña incorrectos'.

- [ ] T007 [HU-01] Integrar el componente GoogleSignInButton e implementar AuthContext con el hook useAuth en React para gestionar el estado de sesión y la redirección automática a la vista principal.
  - Requisitos: RF-001, RF-004, RF-007
  - Depende de: T006
  - Verificación: Renderizar el botón de Google en ambas vistas y comprobar que tras una autenticación exitosa (local o vía Google) el usuario es redirigido a la vista principal.

## Fase 4 · Verificación, pruebas e integración

- [ ] T008 [HU-01] Implementar suite de pruebas automáticas unitarias y de integración para validación de contraseñas, hashing, vinculación de cuentas y endpoints de autenticación (/register, /login, /google).
  - Requisitos: RF-001, RF-002, RF-003, RF-005, RF-006, RF-007
  - Depende de: T007
  - Verificación: Ejecutar la suite de pruebas automatizadas y constatar que todos los casos de validación, error genérico y vinculación de cuentas se superan con éxito.

- [ ] T009 [HU-01] Realizar pruebas manuales end-to-end de los flujos de registro local, inicio de sesión y Google Sign-In, verificando la redirección a la vista principal y los atributos de seguridad de las cookies.
  - Requisitos: RF-003, RF-004, RF-007
  - Depende de: T008
  - Verificación: Comprobar en la consola de herramientas de desarrollo del navegador que las cookies de sesión poseen las banderas HttpOnly, Secure y SameSite, y que la redirección a la vista principal ocurre sin pasos intermedios.

## Supuestos y cuestiones pendientes

- Selección formal del ORM o query builder específico (Prisma, Drizzle, TypeORM o pg/Kysely) para la capa de persistencia sobre PostgreSQL.
- Selección y configuración del proxy inverso perimetral (NGINX, Traefik o Caddy) para la terminación TLS/SSL en entornos de producción.
- Definición y alcance del flujo de recuperación o restablecimiento de contraseña para cuentas locales (diferido fuera de HU-01).
