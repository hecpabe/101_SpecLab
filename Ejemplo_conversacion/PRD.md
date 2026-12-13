# PRD

## 1. Introducción

compartiendoapuntes es una plataforma web colaborativa diseñada para que estudiantes compartan y organicen apuntes y materiales académicos en un único lugar. La solución permite la creación de grupos de estudio con privacidad configurable (públicos o privados), acceso directo mediante enlaces de invitación, repositorio de documentos estructurado en carpetas con control de cuota de almacenamiento de 1 GB por grupo, un canal de chat interno exclusivo y un sistema de notificaciones in-app.

## 2. Objetivos de la aplicación

- Facilitar el acceso y autenticación ágil mediante registro tradicional y Google Sign-In.
- Permitir la creación y administración de grupos de estudio con opciones de visibilidad pública o privada.
- Proveer un espacio colaborativo para subir y organizar archivos académicos (PDF, imágenes, textos) respetando un límite de 1 GB por grupo.
- Integrar canales de comunicación directa y notificaciones internas para mantener informados a los miembros de cada grupo.

## 3. Casos de uso

| Identificador | Nombre | Actor | Descripción |
|---|---|---|---|
| CU-01 | Autenticación de usuarios | Estudiante | El usuario se registra o inicia sesión en la plataforma utilizando correo y contraseña o su cuenta de Google. |
| CU-02 | Creación y configuración de grupos | Estudiante (Administrador del grupo) | El usuario crea un nuevo grupo de estudio y define su visibilidad como público o privado. |
| CU-03 | Unión a un grupo por enlace | Estudiante registrado | El usuario hace clic en un enlace de invitación e ingresa directamente como miembro del grupo sin aprobación manual. |
| CU-04 | Gestión de carpetas y archivos | Miembro del grupo | Los miembros crean carpetas y suben archivos de estudio respetando la cuota de almacenamiento del grupo. |
| CU-05 | Moderación de archivos | Autor del archivo / Administrador del grupo | El creador de un archivo o el administrador del grupo modifican o eliminan el archivo seleccionado. |
| CU-06 | Participación en el chat grupal | Miembro del grupo | Los integrantes del grupo intercambian mensajes de texto en un espacio privado. |
| CU-07 | Recepción de notificaciones in-app | Miembro del grupo | El usuario visualiza alertas en la interfaz sobre nuevos mensajes y archivos cargados. |

## 4. Historias de usuario

### HU-01. Registro e inicio de sesión

**Caso de uso asociado:** CU-01.

Como estudiante, quiero registrarme e iniciar sesión con mi correo o con Google Sign-In, para acceder rápidamente a mi cuenta.

**Criterios de aceptación**

- El formulario permite el registro con nombre, correo válido y contraseña segura.
- Existe un botón funcional de 'Iniciar sesión con Google'.
- Al autenticarse correctamente, el usuario es redirigido a la vista principal de la plataforma.

### HU-02. Crear grupo con visibilidad configurable

**Caso de uso asociado:** CU-02.

Como estudiante, quiero crear un grupo y marcarlo como público o privado, para controlar cómo otros usuarios pueden descubrirlo.

**Criterios de aceptación**

- El creador puede seleccionar entre visibilidad 'Pública' o 'Privada' durante la creación.
- Los grupos públicos aparecen en el directorio y buscador de la plataforma.
- Los grupos privados quedan ocultos de búsquedas y directorios generales.
- El usuario creador adquiere automáticamente el rol de administrador del grupo.

### HU-03. Acceso directo mediante enlace de invitación

**Caso de uso asociado:** CU-03.

Como estudiante registrado, quiero unirme a un grupo usando un enlace de invitación, para ingresar de forma inmediata sin esperar aprobación.

**Criterios de aceptación**

- El administrador puede generar y copiar un enlace único de invitación al grupo.
- Cualquier usuario con sesión activa que abra el enlace se convierte inmediatamente en miembro del grupo.
- Si el usuario no tiene sesión iniciada, se le solicita autenticarse antes de completar la unión al grupo.

### HU-04. Subida de archivos y organización por carpetas

**Caso de uso asociado:** CU-04.

Como miembro de un grupo, quiero crear carpetas y subir archivos PDF, imágenes o documentos de texto, para estructurar los apuntes de clase.

**Criterios de aceptación**

- Cualquier miembro del grupo puede crear carpetas y subcarpetas.
- Se permite subir archivos en formatos PDF, imágenes y documentos de texto.
- El sistema valida el almacenamiento restante del grupo antes de aceptar la subida.
- Si la subida excede el límite acumulado de 1 GB del grupo, se bloquea la operación y se muestra un mensaje de alerta.

### HU-05. Edición y eliminación de materiales

**Caso de uso asociado:** CU-05.

Como autor del archivo o administrador del grupo, quiero editar o eliminar materiales compartidos, para mantener el contenido actualizado y ordenado.

**Criterios de aceptación**

- El autor de un archivo puede modificar su información o eliminarlo.
- El administrador del grupo puede eliminar cualquier archivo del grupo.
- Los miembros que no son autores ni administradores no tienen habilitada la opción de editar ni eliminar archivos ajenos.
- Al eliminar un archivo, se libera el espacio correspondiente en la cuota de 1 GB del grupo.

### HU-06. Chat privado del grupo

**Caso de uso asociado:** CU-06.

Como miembro de un grupo, quiero enviar y leer mensajes en un chat exclusivo, para resolver dudas con mis compañeros de grupo.

**Criterios de aceptación**

- Solo los usuarios que pertenezcan al grupo pueden visualizar y enviar mensajes en el chat.
- Los mensajes muestran el nombre del autor y la fecha/hora de envío.
- El historial de mensajes se mantiene accesible para todos los miembros actuales.

### HU-07. Notificaciones in-app de actividad

**Caso de uso asociado:** CU-07.

Como miembro de un grupo, quiero ver indicadores visuales de mensajes y archivos no leídos, para estar al tanto de las novedades de mis materias.

**Criterios de aceptación**

- Se muestra un icono (campana o badge numérico) en la interfaz ante nuevos mensajes o archivos subidos.
- El indicador refleja el estado de no leído y se actualiza al revisar la sección correspondiente.
- Las alertas solo consideran la actividad de los grupos a los que pertenece el usuario.
