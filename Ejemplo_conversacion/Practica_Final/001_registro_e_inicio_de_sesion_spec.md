# Especificación · HU-01 · Registro e inicio de sesión

## Historia de usuario y alcance

Como estudiante, quiero registrarme e iniciar sesión con mi correo o con Google Sign-In, para acceder rápidamente a mi cuenta.

Enunciado de la historia HU-01: Como estudiante, quiero registrarme e iniciar sesión con mi correo o con Google Sign-In, para acceder rápidamente a mi cuenta. Incluye el registro con formulario (nombre, correo y contraseña), inicio de sesión con credenciales locales, inicio de sesión/registro con Google Sign-In (OAuth 2.0), vinculación automática de cuentas ante coincidencias de correo y redirección a la vista principal con emisión de cookies HttpOnly seguras. Queda fuera del alcance el flujo de restablecimiento o recuperación de contraseña olvidada y la verificación diferida mediante correo electrónico.

## Escenarios de uso

- Flujo principal - Registro local: El estudiante accede a la vista de registro, introduce su nombre completo, un correo electrónico válido y una contraseña que cumple los requisitos mínimos. Envía el formulario; el sistema valida los datos, crea el usuario en base de datos, establece la sesión mediante cookies HttpOnly y redirige automáticamente a la vista principal de la plataforma.
- Flujo principal - Inicio de sesión local: El estudiante introduce su correo registrado y contraseña en la vista de acceso. El sistema valida las credenciales, genera los tokens de sesión en cookies HttpOnly y redirige al usuario a la vista principal.
- Flujo alternativo - Registro e inicio con Google Sign-In: El estudiante pulsa 'Iniciar sesión con Google'. Se autentica en la ventana de consentimiento de Google. Si el correo no existe en el sistema, se crea el usuario con su nombre y correo de Google. Si ya existe, se vincula automáticamente la cuenta de Google al registro existente. En ambos casos, el sistema establece la sesión y redirige inmediatamente a la vista principal.
- Flujo alternativo - Fallo de autenticación local: El estudiante ingresa credenciales incorrectas o inexistentes. El sistema rechaza el intento y muestra en pantalla un mensaje genérico de error impidiendo el acceso.

## Requisitos funcionales

- RF-001 · RF-001: El sistema debe proveer formularios para registro e inicio de sesión local solicitando nombre, correo electrónico y contraseña.
- RF-002 · RF-002: El sistema debe validar que la contraseña del registro local tenga al menos 8 caracteres, conteniendo como mínimo una letra mayúscula, una letra minúscula y un número.
- RF-003 · RF-003: El sistema debe permitir el acceso inmediato tras el registro local sin requerir confirmación o activación previa por correo electrónico.
- RF-004 · RF-004: El sistema debe incorporar un botón de autenticación con Google (OAuth 2.0) accesible en las pantallas de registro e inicio de sesión.
- RF-005 · RF-005: El sistema debe vincular de forma automática el identificador de Google a la cuenta existente cuando el correo provisto por Google coincida con uno previamente registrado mediante formulario.
- RF-006 · RF-006: Ante credenciales inválidas en el inicio de sesión local, el sistema debe responder con el mensaje genérico 'Correo o contraseña incorrectos' sin especificar si el error proviene del correo o de la contraseña.
- RF-007 · RF-007: Tras una autenticación exitosa (local o vía Google), el sistema debe emitir tokens de sesión en cookies seguras HttpOnly y redirigir al usuario a la vista principal de la plataforma.

## Criterios de aceptación

- 1. Given un visitante no autenticado en la página de registro, When completa el formulario con un nombre, un correo no registrado y una contraseña de 8 o más caracteres con mayúscula, minúscula y número, y envía el formulario, Then se crea la cuenta, se establecen las cookies de sesión y se le redirige a la vista principal.
- 2. Given un usuario registrado localmente, When ingresa su correo y contraseña correctos en el formulario de inicio de sesión, Then el sistema valida sus credenciales y lo redirige a la vista principal con la sesión iniciada.
- 3. Given un visitante en la pantalla de inicio de sesión o registro, When hace clic en 'Iniciar sesión con Google' y autoriza con una cuenta no registrada previamente, Then el sistema crea su usuario usando el nombre y correo de Google y lo redirige a la vista principal sin pasos intermedios.
- 4. Given un usuario registrado previamente con correo y contraseña, When inicia sesión a través de Google con ese mismo correo, Then el sistema vincula automáticamente la cuenta de Google al usuario existente y le concede acceso directo a la vista principal.
- 5. Given un usuario en el formulario de inicio de sesión, When introduce un correo no registrado o una contraseña errónea, Then el sistema no inicia sesión y muestra el mensaje 'Correo o contraseña incorrectos'.

## Casos límite

- Intento de registro con un correo electrónico que ya existe asociado a credenciales locales: el sistema debe rechazar el registro e informar que el correo ya está en uso.
- Cancelación o denegación de permisos en la ventana de consentimiento de Google Sign-In: la plataforma debe interceptar la respuesta de cancelación, mantener al usuario en la vista de acceso e informarle que el proceso no se completó.
- Intento de envío de formulario de registro con campos vacíos o contraseñas que no cumplen con los 8 caracteres o la combinación de mayúscula, minúscula y número: el sistema debe bloquear el envío y mostrar advertencias de validación específicas en el cliente.
- Fallo en la comunicación con los servidores de autenticación de Google: el sistema debe capturar el error y mostrar un mensaje amigable indicando que el servicio no está disponible temporalmente.

## Supuestos y cuestiones pendientes

- Mecanismo y alcance del flujo de recuperación/restablecimiento de contraseña olvidada para cuentas locales (queda fuera de HU-01).
- Definición técnica de los tiempos de expiración y política de rotación de tokens en cookies HttpOnly (se resolverá en la etapa de diseño técnico).
