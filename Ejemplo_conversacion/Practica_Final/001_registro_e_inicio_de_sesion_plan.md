# Plan · HU-01 · Registro e inicio de sesión

[Especificación](001_registro_e_inicio_de_sesion_spec.md)

## Resumen

Implementacion del sistema de autenticacion y registro de usuarios para HU-01, que cubre el registro y login local con validacion de requisitos de contrasena segura y hashing con Argon2id, la integracion de Google Sign-In mediante Google Identity Services y validacion criptografica en Node.js, asi como la emision y rotacion de tokens de sesion (Access Token de 15 minutos y Refresh Token de 7 dias con revocacion) gestionados en cookies HttpOnly. En React, se estructurara el estado global con Context API y useAuth, gestionando la redireccion automatica a la vista principal tras una autenticacion valida.

## Contexto técnico

Frontend desarrollado en React con Google Identity Services SDK y Context API para el estado de autenticacion. Backend en Node.js estructurado como API REST, empleando la libreria argon2 para hashing de contrasenas y google-auth-library para la validacion de tokens de Google. Base de datos PostgreSQL para almacenar usuarios y control de sesiones activas. Persistencia de sesion en el navegador mediante cookies HttpOnly, Secure y SameSite para Access y Refresh Tokens mitigando riesgos de seguridad.

## Componentes afectados

- Vistas y formularios de interfaz en React (AuthView, LoginForm, RegisterForm, GoogleSignInButton) con validaciones en cliente.
- Proveedor global de sesion en React (AuthContext, useAuth) con cliente HTTP configurado para envio automatico de cookies.
- Rutas y controlador de autenticacion en Node.js (/api/auth/register, /api/auth/login, /api/auth/google, /api/auth/me, /api/auth/refresh, /api/auth/logout).
- Modulo de seguridad y criptografia en Node.js (hashing con Argon2id, gestion de JWT y verificacion de ID Tokens de Google).
- Esquema de base de datos en PostgreSQL con tablas de usuarios (id, nombre, correo, password_hash, google_id, created_at) y registro de sesiones/tokens de refresco activos.

## Fases

- 1. Preparacion: Creacion del modelo relacional en PostgreSQL para usuarios y sesiones de refresco, configuracion de variables de entorno para secretos JWT y credenciales de Google OAuth 2.0, e instalacion de librerias base (argon2, google-auth-library, jsonwebtoken).
- 2. Implementacion de API Backend: Desarrollo de endpoints de registro local, login local, autenticacion con Google (/api/auth/google) y comprobacion de sesion (/api/auth/me), aplicando hashing Argon2id, generacion de cookies HttpOnly y rotacion de Refresh Tokens con control de revocacion.
- 3. Implementacion de Frontend React: Construccion de pantallas y componentes de formulario de acceso y registro, integracion del boton oficial de Google Identity Services, configuracion de AuthContext con hook useAuth y navegacion hacia la vista principal.
- 4. Verificacion y pruebas: Ejecucion de pruebas de registro e inicio de sesion local, comprobacion de errores genericos ante credenciales invalidas, verificacion de vinculacion automatica con cuenta de Google y comprobacion de directivas de seguridad en cookies.

## Dependencias

- Configuracion de proyecto y credenciales de Client ID en Google Cloud Console para Google Sign-In.
- Instancia en ejecucion de PostgreSQL accesible desde el entorno de desarrollo y produccion de Node.js.
- Definicion de variables de entorno para secretos criptograficos de JWT y politicas de cookies.

## Verificación

- Validar registro local exitoso con nombre, correo valido y contrasena segura, confirmando que la contrasena se almacena hasheada con Argon2id en PostgreSQL, se emiten cookies HttpOnly y el usuario es redirigido a la vista principal.
- Validar inicio de sesion local correcto y comprobar que ante credenciales invalidas se responde con el mensaje generico 'Correo o contrasena incorrectos'.
- Validar inicio de sesion con Google tanto para usuarios nuevos como para existentes con el mismo correo, asegurando la vinculacion automatica y acceso directo a la plataforma.
- Verificar en las herramientas de desarrollo del navegador que los Access Tokens y Refresh Tokens se establecen con atributos HttpOnly, Secure y politicas de expiracion correspondientes.

## Supuestos y cuestiones pendientes

- Seleccion formal del ORM o query builder especifico (Prisma, Drizzle, TypeORM o pg/Kysely) para la capa de persistencia sobre PostgreSQL.
- Definicion y despliegue del proxy inverso perimetral (NGINX, Traefik o Caddy) encargado de la terminacion TLS/SSL para el funcionamiento de cookies seguras en produccion.
