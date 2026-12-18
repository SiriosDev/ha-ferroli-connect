<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

# Ferroli Connect para Home Assistant

[🇬🇧English](README.md) | 🇪🇦Español | [🇮🇹Italiano](README.it.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

<p align="center">Integra tu caldera y tus termostatos Ferroli Connect en Home Assistant: consulta temperaturas y estados, gestiona consignas y, si quieres, envía programas semanales.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Última versión">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licencia MIT">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Probado con Home Assistant 2026.10">
</p>

> **Integración comunitaria no oficial.** Ferroli no desarrolla, aprueba,
> respalda ni ofrece soporte para este proyecto, que no está afiliado a la
> empresa. Ferroli y todos los demás nombres de productos, logotipos y marcas
> pertenecen a sus respectivos propietarios. La compatibilidad depende de tus
> dispositivos y de los datos disponibles a través de Ferroli Connect.

## Qué puedes hacer

Conecta tu cuenta de Ferroli Connect a Home Assistant para consultar en un
mismo lugar la información de la caldera y los termostatos:

- consultar la temperatura de la habitación y el estado del termostato;
- ver las temperaturas de calefacción y agua caliente sanitaria, la actividad
  y el estado de error de la caldera;
- ajustar las consignas del termostato y la caldera después de activar sus
  controles;
- consultar y editar programas semanales desde un panel y una tarjeta.

Las lecturas son informativas y las funciones dependen de los datos que
proporcionen tu sistema y el servicio en la nube. No se puede controlar el
relé de la caldera.

## Instalación

Necesitas Home Assistant y una cuenta Ferroli Connect con al menos un
dispositivo visible en la aplicación. Home Assistant debe poder acceder a los
servicios de Ferroli Connect. La integración se ha probado con Home Assistant
Core 2026.10.x; todavía no se ha declarado una versión mínima.

### 1. Instala desde Marketplace

1. Abre **Marketplace** en Home Assistant.
2. Busca **Ferroli Connect**.
3. Abre la ficha de la integración y selecciona **Instalar**.
4. Sigue las indicaciones para completar la instalación o reiniciar Home Assistant.

Si no aparece, añade
`https://github.com/netcraker01/ha-ferroli-connect` en
**HACS → Añadir desde enlace**.
Después descarga Ferroli Connect y, si es necesario, reinicia Home Assistant.

### 2. Instala con HACS (2026.11 y anteriores)

Si Ferroli Connect no está disponible en Marketplace, puedes usar HACS:

1. Abre **HACS → Integraciones → Explorar y descargar**.
2. Busca **Ferroli Connect**, abre su página y selecciona **Descargar**.
3. Reinicia Home Assistant.

Si no aparece, añade
`https://github.com/netcraker01/ha-ferroli-connect` en
**HACS → ⋮ → Repositorios personalizados** y elige la categoría
**Integración**. Después descarga Ferroli Connect y reinicia Home Assistant.

### 3. Instalación manual

1. Descarga la última versión desde
   [GitHub Releases](https://github.com/netcraker01/ha-ferroli-connect/releases/latest).
2. En el directorio de configuración de Home Assistant (donde está
   `configuration.yaml`), crea `custom_components` si aún no existe.
3. Copia la carpeta `custom_components/ferroli_connect` de los archivos
   descargados en ese directorio. La ruta final debe ser
   `custom_components/ferroli_connect/manifest.json`.
4. Reinicia Home Assistant.

Para actualizar una instalación manual, sustituye la carpeta de la integración
por la de la nueva versión y reinicia Home Assistant.

## Configuración

1. Ve a **Ajustes → Dispositivos y servicios → Añadir integración**.
2. Busca **Ferroli Connect** e introduce el usuario y la contraseña de tu
   cuenta.
3. Selecciona el dispositivo que quieras añadir.
4. Si quieres, selecciona el modelo de la caldera para consultar información
   sobre códigos de error.

La contraseña se usa para iniciar sesión, pero no se guarda. Home Assistant
almacena tu nombre de usuario y un token de acceso para mantener la conexión.
Protege la configuración de Home Assistant y sus copias de seguridad.

Si caduca el token, Home Assistant te pedirá que vuelvas a iniciar sesión.
Introduce tus credenciales de Ferroli Connect para renovar la conexión.

## Funciones

### Supervisión

Sin activar ningún control, Home Assistant puede mostrar la temperatura y el
estado del termostato, las temperaturas del agua de calefacción y del agua
caliente sanitaria, la actividad de la calefacción y del quemador, la presión
del agua, la modulación y el modo Verano/Invierno cuando lo comunica el
dispositivo. Algunas lecturas y entidades de diagnóstico dependen de los datos
del modelo.

### Catálogos de errores de caldera

Hay catálogos opcionales para estos modelos:

- [BLUEHELIX HITECH RRT C](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.pdf)
- [BLUEHELIX ALPHA C](custom_components/ferroli_connect/error_codes/bluehelix_alpha_c.pdf)
- [BLUEHELIX HITECH RRT K 50](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_k_50.pdf)
- [BLUEHELIX THETA 24 C](custom_components/ferroli_connect/error_codes/bluehelix_theta_24_c.pdf)

Las descripciones son orientativas, no un diagnóstico. Consulta siempre el
manual oficial de la caldera y a un técnico cualificado. Confirmar una
reparación en Home Assistant solo cierra la notificación; no envía comandos a
la caldera ni verifica que se haya resuelto la avería.

<details>
<summary>Contribuye con un catálogo de códigos de error</summary>

¿Tienes un modelo de caldera que no aparece en la lista? Ayúdanos a ampliar
los catálogos con un archivo JSON que siga la estructura de un
[catálogo existente](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.json),
con las secciones localizadas `definitions`, `extras` y `codes`. Abre una
pull request con el catálogo y registra el modelo en
[`const.py`](custom_components/ferroli_connect/const.py); si necesitas ayuda,
abre una [issue](https://github.com/netcraker01/ha-ferroli-connect/issues).
</details>

## Los controles requieren tu autorización explícita

Al añadir la integración solo se habilitan las lecturas. **Ningún control se
autoriza automáticamente.** Durante la configuración del dispositivo, marca
explícitamente cada opción que quieras o actívala después desde
**Ajustes → Dispositivos y servicios → Ferroli Connect → Configurar**. Los
tres permisos son independientes:

- **«Entendido, activar el control del termostato»**: añade los controles de
  temperatura y modo del termostato de habitación. Home Assistant espera una
  lectura actualizada que coincida con el comando.
- **«Entendido, activar el control de los puntos de consigna de la caldera»**:
  añade los controles de objetivo del agua de calefacción y del agua caliente
  sanitaria. Home Assistant espera la confirmación de la telemetría.
- **«Entendido, activar el envío de la programación y las temperaturas T1 /
  T2 / T3»**: añade los controles de temperatura de las franjas, el editor y
  el envío de programas. El resultado se indica como **enviado**, pero no
  confirma que el termostato lo haya guardado o aplicado.

Si dejas una opción sin marcar, no se crean sus controles. Puedes cambiar la
selección más adelante en **Configurar**; Home Assistant recargará la
integración después de guardar.

El control del termostato admite **Heat/Off** y los modos
**Manual**, **Vacaciones** y **Programación**. Para algunos cambios, el
termostato debe comunicar primero un estado conocido y una consigna manual
guardada.

Rangos admitidos:

- agua de calefacción: **25–85 °C**, en pasos de 1 °C;
- agua caliente sanitaria: **30–65 °C**, en pasos de 1 °C;
- consigna de la habitación: **5–35 °C**, en pasos de 0,5 °C;
- temperaturas de programa T1/T2/T3: **5–35 °C**, en pasos de 0,5 °C.

## Programa semanal

Activa **«Entendido, activar el envío de la programación y las temperaturas
T1 / T2 / T3»** en las opciones de la integración. Después puedes abrir el
panel de programación en la barra lateral o añadir la tarjeta al dashboard.
La tarjeta incluye un **editor visual** con título opcional y un selector de
la entidad del sensor de programación. También puedes configurarla en YAML:

```yaml
type: custom:ferroli-weekly-schedule
title: Programa de calefacción # opcional
entity: sensor.thermostat_program_temperature # opcional; también seleccionable en el editor visual
# device_id: "0123ABCD" # compatibilidad con tarjetas antiguas; para tarjetas nuevas, usa entity
```

`type` es obligatorio. `title` cambia el encabezado. `entity` selecciona el
sensor de temperatura programada de un termostato; al definirlo, se oculta el
selector de termostato de la tarjeta. Ambos campos opcionales también están
disponibles en el editor visual. Los dashboards existentes pueden conservar el
campo heredado `device_id`.

Elige un termostato y un día, actualiza sus lecturas y edita los intervalos de
media hora. Las franjas son **T1 – Antihielo**, **T2 – Económica** y
**T3 – Confort**.

La integración lee los programas diarios y las temperaturas T1/T2/T3 durante
el sondeo periódico. Solo se muestran los días que devuelve el termostato y
deben estar disponibles los siete para enviar la semana completa. Si todavía
no hay un programa disponible, el editor crea un borrador con T2/Económica en
todas las franjas; **no se envía hasta que lo confirmes**.

Un envío correcto confirma únicamente que se publicó el mensaje, no que el
termostato haya guardado o aplicado el cambio. Cuando se muestra un valor
enviado, aparece como **enviado / sin confirmar**. Los indicadores de envío
locales se pierden al recargar la integración; el sondeo sigue proporcionando
las lecturas del dispositivo.

## Privacidad y limitaciones

- La integración se comunica con los servicios en la nube de Ferroli Connect;
  no necesitas configurar un broker MQTT local.
- Esta integración se conecta a los mismos servidores que la aplicación
  Ferroli Connect. Al igual que la aplicación, su funcionamiento depende
  directamente de la conexión a Internet con esos servicios. Si tienes los
  conocimientos técnicos y el hardware para ejecutar una redirección DNS, puedes usar esta alternativa local:
  
  [![Repositorio GitHub de la Alternativa Local](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)
  [![Link directo de la Alternativa Local en el Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- La contraseña no se guarda, pero sí el token de acceso. Protege los archivos
  y las copias de seguridad de Home Assistant.
- Es un proyecto comunitario; no se han verificado todas las combinaciones de
  caldera, termostato y firmware.
- Los programas y las temperaturas T1/T2/T3 se leen mediante sondeo, pero el
  envío de un cambio no confirma por sí solo que el dispositivo lo haya
  guardado.
- No están disponibles el control del relé de la caldera ni la consulta del
  historial de alarmas.
- La interfaz de Home Assistant está traducida al inglés, español, italiano,
  griego, polaco y rumano.

Para consultar los servicios, los límites del protocolo y las instrucciones
de prueba, lee la [referencia técnica](docs/TECHNICAL.md) (en inglés).

## Solución de problemas

- **Credenciales no válidas:** comprueba el usuario y la contraseña de Ferroli
  Connect y vuelve a intentarlo. Si ya estaba configurada, completa la
  solicitud de reautenticación de Home Assistant.
- **No se encontraron dispositivos:** comprueba que la cuenta tenga un
  dispositivo registrado y visible en la aplicación Ferroli Connect.
- **Entidades no disponibles:** comprueba la conexión a Internet de Home
  Assistant y que el dispositivo esté accesible a través de Ferroli Connect.
  La disponibilidad depende de los datos que proporcione el dispositivo.
- **Se rechaza un comando:** comprueba que su opción de control esté activada.
  El termostato también puede necesitar comunicar un estado conocido y una
  consigna manual guardada.
- **Programa incompleto:** actualiza las lecturas del termostato. Los días que
  falten no se rellenan automáticamente; deben estar disponibles los siete
  para enviar la semana completa.

Para informar de un problema, abre una
[incidencia en GitHub](https://github.com/netcraker01/ha-ferroli-connect/issues)
e indica el modelo de caldera y las versiones de Home Assistant y de la
integración. Elimina las contraseñas, los tokens y las credenciales de los
registros antes de compartirlos.

## Licencia y marcas

Publicado bajo la [licencia MIT](LICENSE). Ferroli y todos los demás nombres
de productos, logotipos y marcas mencionados pertenecen a sus respectivos
propietarios.
