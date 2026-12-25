<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Última versión](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![Licencia](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Compatible con Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

[![Release Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/release-source.yml?style=for-the-badge&label=Release)][RELEASE_WF_URL]
[![HACS Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hacs.yml?style=for-the-badge&label=HACS)][HACS_WF_URL]
[![Hassfest Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hassfest.yml?style=for-the-badge&label=Hassfest)][HASSFEST_WF_URL]
[![Error Catalogue Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/validate-error-catalogues.yml?style=for-the-badge&label=Catalogues)][ERROR_WF_URL]

</div>

[HA_URL]: https://home-assistant.io/
[LICENSE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/blob/main/LICENSE
[RELEASE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release.yml
[RELEASE_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release-source.yml
[HACS_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hacs.yml
[HASSFEST_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hassfest.yml
[ERROR_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/validate-error-catalogues.yml

# Ferroli Connect para Home Assistant

[🇬🇧English](README.md) | 🇪🇦Español | [🇮🇹Italiano](README.it.md) | [🇫🇷Français](README.fr.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

> Un agradecimiento especial a [@netcraker01](https://github.com/netcraker01) por crear la integración original y sentar las bases de este proyecto.

**Integra tu caldera y tus termostatos Ferroli Connect en Home Assistant: consulta temperaturas y estados, gestiona consignas y, si quieres, envía programas semanales.**

## Qué puedes hacer

Conecta tu cuenta de Ferroli Connect a Home Assistant para consultar en un
mismo lugar la información de la caldera y los termostatos:

- supervisa y edita las temperaturas de la habitación y del agua, o el estado
  del termostato;
  - incluye la actividad y modulación del quemador, así como códigos de error
    con descripciones;
- consulta y edita programas semanales desde un panel específico o una tarjeta
  de dashboard.

> [!TIP]
>
> Las lecturas son meramente orientativas; guíate siempre por el hardware real
> y las instrucciones del fabricante. Las funciones disponibles pueden variar en
> función de los datos facilitados por la caldera.

## Instalación

Necesitas Home Assistant y una cuenta Ferroli Connect con al menos un
dispositivo visible en la aplicación. Home Assistant debe poder acceder a los
servicios de Ferroli Connect. La integración se ha probado con Home Assistant
Core 2026.10.x; por ahora no se ha declarado una versión mínima.

### 1. Instalar desde Marketplace

1. Abre **Marketplace** en Home Assistant.
2. Busca **Ferroli Connect**.
3. Abre la ficha de la integración y selecciona **Instalar**.
4. Sigue las indicaciones para terminar la configuración o reiniciar Home Assistant.

Si no aparece, añade
`https://github.com/SiriosDev/ha-ferroli-connect` en
**Marketplace → Añadir desde enlace**.
Después descarga Ferroli Connect y, si es necesario, reinicia Home Assistant.

### 2. Instalar con HACS (2026.11 y anteriores)

Si Ferroli Connect no está disponible en Marketplace, puedes usar HACS:

1. Abre **HACS → Integraciones → Explorar y descargar**.
2. Busca **Ferroli Connect**, abre su página y selecciona **Descargar**.
3. Reinicia Home Assistant.

Si no aparece, añade
`https://github.com/SiriosDev/ha-ferroli-connect` en
**HACS → ⋮ → Repositorios personalizados**, seleccionando la categoría
**Integración**. Después descarga Ferroli Connect y reinicia Home Assistant.

### 3. Instalación manual

1. Descarga la última versión desde
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
2. En el directorio de configuración de Home Assistant (donde está
   `configuration.yaml`), crea `custom_components` si todavía no existe.
3. Copia la carpeta `custom_components/ferroli_connect` de los archivos
   descargados en ese directorio. La ruta final debe ser
   `custom_components/ferroli_connect/manifest.json`.
4. Reinicia Home Assistant.

Para actualizar una instalación manual, sustituye la carpeta de la integración
por la carpeta de la nueva versión y reinicia Home Assistant.

## Configuración

1. Ve a **Ajustes → Dispositivos y servicios → Añadir integración**.
2. Busca **Ferroli Connect** e introduce el usuario y la contraseña de tu cuenta.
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

La integración crea entidades de supervisión a partir de los datos que
comunican el gateway, la caldera y los termostatos. Algunas lecturas dependen
del modelo o solo aparecen cuando el dispositivo comunica un valor válido.

| Entidad                                 | Información que muestra                                                                                                                                                         | Depende del dispositivo |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- |
| Termostato de habitación                | Temperatura actual y objetivo, y estados: `Off` (mediante `State` de la entidad **Climate**) y `Manual`, `Vacation` o `Schedule` (mediante `Preset` de la entidad **Climate**). | ❌                      |
| Temperatura de habitación               | Temperatura actual comunicada por cada termostato.                                                                                                                              | ❌                      |
| Temperatura del agua de calefacción     | Temperatura actual del agua de calefacción.                                                                                                                                     | ❌                      |
| Temperatura del agua caliente sanitaria | Temperatura actual del agua caliente sanitaria.                                                                                                                                 | ❌                      |
| Actividad del quemador                  | Indica si el quemador está encendido.                                                                                                                                           | ❌                      |
| Modulación del quemador                 | Modulación del quemador en porcentaje.                                                                                                                                          | ✔️                      |
| Actividad del agua de calefacción       | Indica si la actividad del agua de calefacción está activa.                                                                                                                     | ✔️                      |
| Actividad del agua caliente sanitaria   | Indica si la actividad de ACS está activa.                                                                                                                                      | ✔️                      |
| Presión del agua                        | Presión en bares, cuando se comunica. (Desactivada de forma predeterminada.)                                                                                                    | ✔️                      |
| Error de la caldera                     | Indicador de error con su código y, si está disponible, una breve descripción de la anomalía, la causa y la posible solución. [⚠️](#información-sobre-errores-de-la-caldera)    | ✔️                      |
| Modo invierno/verano                    | Verano, Invierno u Off (solo si el dispositivo lo admite).                                                                                                                      | ✔️                      |
| Diagnóstico del dispositivo             | Identificadores, versiones, señal y otros metadatos del gateway, la caldera y el termostato, cuando se proporcionan. (Desactivado de forma predeterminada.)                     | ✔️                      |

### Controles

> [!WARNING]
>
> Los controles solo se crean cuando se habilita su autorización correspondiente
> durante la configuración o en las opciones de la integración. Consulta
> [Los controles requieren tu autorización explícita](#los-controles-requieren-tu-autorización-explícita)
> para conocer los permisos y rangos admitidos.

| Control                                       | Función                                                                                                                                                 |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Termostato de habitación                      | Ajusta la temperatura objetivo y el modo mediante Off (**Mode** de la entidad Climate), Manual, Vacation y Schedule (**Preset** de la entidad Climate). |
| Objetivo del agua de calefacción              | Ajusta el objetivo del agua de calefacción de la caldera entre 25–85 °C, en pasos de 1 °C.                                                              |
| Objetivo del agua caliente sanitaria          | Ajusta el objetivo de ACS de la caldera entre 30–65 °C, en pasos de 1 °C.                                                                               |
| Programa semanal                              | Edita y envía programas del termostato desde el panel, la tarjeta de dashboard o las acciones indicadas abajo.                                          |
| Temperaturas de programa/zonas de calefacción | Ajusta las temperaturas Antihielo, Económica y Confort entre 5–35 °C, en pasos de 0,5 °C.                                                               |

El relé interno de la caldera no está disponible para el control directo a
través de Connect™. No se ofrece este control.

Según cómo gestione el gateway un comando, es posible que se entregue sin
aplicarse. Para cambios importantes, como programas o temperaturas del agua,
verifica el resultado después de la siguiente actualización periódica o
vuelve a cargar la integración. Para los programas también puedes usar el
botón de actualización de la tarjeta o del panel.

#### Programa semanal

| Detalle del programa | Comportamiento                                                                                                              |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Semana y franjas     | Siete días, empezando por el domingo, con 48 intervalos de media hora al día.                                               |
| Temperaturas         | `1` = T1/Antihielo, `2` = T2/Económica y `3` = T3/Confort. Las temperaturas de las tres franjas se configuran por separado. |
| Envío                | Para enviar la semana completa deben estar disponibles los siete días.                                                      |

##### Tarjeta y panel

Después de habilitar el envío de programas, abre **Connect Schedule** en la
barra lateral de Home Assistant o añade la tarjeta personalizada a un
dashboard. La tarjeta puede seguir un termostato concreto.

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
show_temperatures: false # optional; defaults to true
show_title: false # optional; defaults to true
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

| Opción YAML                        | Obligatoria | Descripción                                                                                                                                                                    |
| ---------------------------------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `type`                             | Sí          | Debe ser `custom:ferroli-weekly-schedule`.                                                                                                                                     |
| `title`                            | No          | Cambia el encabezado de la tarjeta.                                                                                                                                            |
| `show_title`                       | No          | Muestra el encabezado de la tarjeta. Predeterminado `true`; esta opción no afecta a la barra de título del panel.                                                              |
| `entity`                           | No          | Selecciona el sensor de temperatura programada de un termostato. Al definirlo, se oculta el selector de termostato de la tarjeta; también se puede elegir en el editor visual. |
| `device_id`                        | No          | Alternativa heredada para dashboards existentes. Para tarjetas nuevas, es preferible `entity`.                                                                                 |
| `show_temperatures`                | No          | Muestra los controles T1/T2/T3 junto al selector del día. El valor predeterminado es `true`.                                                                                   |
| `show_active_slot`                 | No          | Resalta el intervalo activo de media hora. El valor predeterminado es `true`; se puede desactivar en el editor visual o establecer en `false`.                                 |
| `t1_color`, `t2_color`, `t3_color` | No          | Personalizan los colores T1, T2 y T3. Define cada color como una lista RGB (por ejemplo, `[52, 152, 219]`); si se omiten, se usan los colores del tema de Home Assistant.      |
| `active_slot_color`                | No          | Define el color del resaltado del intervalo activo como una lista RGB (por ejemplo, `[46, 125, 50]`). Si se omite, se usa el color del tema de Home Assistant.                 |

| Función de tarjeta/panel | Comportamiento                                                                                                                                                      |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Selector de termostato   | Elige un termostato mediante su entidad de programa; se oculta automáticamente si la tarjeta está configurada con un solo termostato.                               |
| Selector de día          | Elige un día de la semana, de domingo a sábado; de forma predeterminada se muestra el día actual.                                                                   |
| Controles de temperatura | Ajusta T1/Antihielo, T2/Económica y T3/Confort junto al selector del día. La tarjeta puede ocultarlos con `show_temperatures: false`; el panel siempre los muestra. |
| Editor visual            | Permite configurar el resaltado de la hora activa y los colores de T1/T2/T3 y del resaltado.                                                                        |
| Barra del panel          | Muestra el título del panel y un botón para volver; la acción de actualización permanece a la derecha.                                                              |
| Actualizar               | Actualiza los datos del programa.                                                                                                                                   |
| Editar programa          | Cambia los intervalos de media hora con **T1 – Antihielo**, **T2 – Económica** o **T3 – Confort**. Arrastra y haz clic en las zonas para modificarlas.              |
| Editar temperatura       | Cambia la temperatura de **T1 – Antihielo**, **T2 – Económica** o **T3 – Confort**.                                                                                 |

##### Acciones

Estos servicios con respuesta están disponibles cuando se habilita el envío de
programas. Selecciona el dispositivo del termostato en Home Assistant; los
valores del programa usan `1` para T1, `2` para T2 y `3` para T3.

| Servicio                            | Campos y comportamiento                                                                                                                     |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `ferroli_connect.set_schedule`      | Requiere las listas de los siete días, cada una con exactamente 48 valores (`1`, `2` o `3`). Envía el programa completo.                    |
| `ferroli_connect.set_schedule_slot` | Requiere un día, un índice inicial (`0`–`47`) y un valor (`1`–`3`). El índice final inclusivo es opcional y modifica todo el rango.         |
| `ferroli_connect.read_schedule`     | Lee un día seleccionado o la programación semanal completa. El tiempo de espera opcional es de 1–120 segundos (10 de forma predeterminada). |

##### `ferroli_connect.set_schedule`

| Campo                  | Obligatorio | Descripción                                                                                                                                                                                              |
| ---------------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Dispositivo de destino | Sí          | Selecciona el dispositivo del termostato en Home Assistant.                                                                                                                                              |
| `sunday`–`saturday`    | Sí          | Proporciona las listas de los siete días. Cada una debe contener exactamente 48 valores de media hora: `1` para T1/Antihielo, `2` para T2/Económica o `3` para T3/Confort, en orden de domingo a sábado. |

Ejemplo:

```yaml
service: ferroli_connect.set_schedule
target:
  device_id: "0123ABCD"
data:
  sunday:
    - 1 # 00:00–00:30
    - 2 # 00:30–01:00
    - 3 # 01:00–01:30
    # ... 45 more values ...
  monday: # Same as sunday
  tuesday: # Same as sunday
  wednesday: # Same as sunday
  thursday: # Same as sunday
  friday: # Same as sunday
  saturday: # Same as sunday
```

##### `ferroli_connect.set_schedule_slot`

| Campo                  | Obligatorio | Descripción                                                                                             |
| ---------------------- | ----------- | ------------------------------------------------------------------------------------------------------- |
| Dispositivo de destino | Sí          | Selecciona el dispositivo del termostato en Home Assistant.                                             |
| `day`                  | Sí          | Día que se va a cambiar: `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday` o `saturday`. |
| `start_time`           | Sí          | Índice de intervalo de media hora entre `0` y `47`; por ejemplo, `13` corresponde a las 06:30.          |
| `end_time`             | No          | Índice final inclusivo opcional entre `0` y `47`.                                                       |
| `value`                | Sí          | Franja de temperatura: `1` para T1/Antihielo, `2` para T2/Económica o `3` para T3/Confort.              |

Ejemplo:

```yaml
service: ferroli_connect.set_schedule_slot
target:
  device_id: "0123ABCD"
data:
  day: monday
  start_time: 13
  end_time: 16 # optional, inclusive; omit to change only slot 13
  value: 2
```

El servicio utiliza un programa válido conocido para ese día. Si no hay una
base disponible, lee el día antes de cambiar el intervalo solicitado.

### Información sobre errores de la caldera

Los catálogos de códigos de error son opcionales. En el flujo de configuración,
el selector muestra las calderas disponibles como
`<fabricante> - <nombre de la caldera>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Hitech Rrt C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json)
- ⚠️⚠️ **No probado en calderas reales, pero debería funcionar** ⚠️⚠️
- [Atlas D](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d.json)
- [Atlas D Eco 30 42 K 100 130 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_30_42_k_100_130_unit.json)
- [Atlas D Eco 56 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_56_unit.json)
- [Atlas D Eco Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_si_unit.json)
- [Atlas D Eco Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_unit.json)
- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- [Bluehelix Hitech B 34 K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_b_34_k_50.json)
- [Bluehelix Hitech Rrt H 2022](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2022.json)
- [Bluehelix Hitech Rrt H 2025](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2025.json)
- [Bluehelix Hitech Rrt K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_k_50.json)
- [Bluehelix Theta 24 C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_theta_24_c.json)
- [Divatech D Ln C](custom_components/ferroli_connect/error_codes/Ferroli/divatech_d_ln_c.json)
- [Silent D Eco 30 Cond K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_k_100_unit.json)
- [Silent D Eco 30 Cond Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_si_unit.json)
- [Silent D Eco 30 Cond Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_unit.json)
- [Silent D Eco 30 K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_k_100_unit.json)
- [Silent D Eco 30 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_si_unit.json)
- [Silent D Eco 30 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_unit.json)
- [Silent D Eco 40 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_40_si_unit.json)
- ⚠️⚠️ **No probado en calderas reales, puede que no funcione correctamente** ⚠️⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Las descripciones son orientativas, no diagnósticos. Consulta siempre los
> manuales oficiales de la caldera y del gateway o a un técnico cualificado.
> Confirmar una reparación en Home Assistant solo cierra la notificación; no
> envía un comando a la caldera ni verifica que se haya resuelto la avería.

<details>
<summary>Colabora con un catálogo de códigos de error</summary>

¿Tienes un modelo de caldera que no aparece en la lista? Ayuda a ampliar los
catálogos con un archivo JSON que siga la estructura de un
[catálogo existente](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
incluidos el campo raíz `name` y las secciones localizadas `definitions`,
`extras` y `codes`. Colócalo en la carpeta del fabricante; el selector
descubre los catálogos automáticamente. Abre una pull request con el
catálogo; si necesitas ayuda, abre una
[issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).
Consulta la [guía de contribución](CONTRIBUTING.md) para conocer los
requisitos de estructura, fuentes y validación.

</details>

## Los controles requieren tu autorización explícita

Por la naturaleza de estos controles y su posible impacto en el sistema, es
necesaria una autorización explícita antes de poder utilizarlos. Añadir la
integración solo habilita las lecturas. **Ningún control se autoriza
automáticamente.** Durante la configuración del dispositivo, marca
explícitamente cada opción deseada o actívala más tarde desde
**Ajustes → Dispositivos y servicios → Ferroli Connect → Configurar**. Los
tres permisos son independientes:

- **«Entendido, activar el control del termostato»**: añade controles de
  temperatura y modo del termostato de habitación.
- **«Entendido, activar el control de consignas de la caldera»**: añade
  controles de objetivo del agua de calefacción y del agua caliente sanitaria.
- **«Entendido, activar el envío del programa y las temperaturas T1/T2/T3»**:
  añade controles de temperatura del programa, el editor y el envío.

Si una opción no está marcada, no se crean sus controles. Puedes cambiar la
selección más tarde en **Configurar**.

El control del termostato admite **Heat/Off** y los preajustes **Manual**,
**Vacation** y **Schedule**.

Rangos admitidos:

- agua de calefacción: **25–85 °C**, en pasos de 1 °C;
- agua caliente sanitaria: **30–65 °C**, en pasos de 1 °C;
- consigna de la habitación: **5–35 °C**, en pasos de 0,5 °C;
- temperaturas de programa T1/T2/T3: **5–35 °C**, en pasos de 0,5 °C.

## Privacidad y limitaciones

- La integración se comunica con los servicios en la nube de Ferroli Connect;
  no necesitas configurar un broker MQTT local.
- Esta integración se conecta a los mismos servidores que la aplicación
  Ferroli Connect. Al igual que la aplicación, depende directamente de una
  conexión a Internet con esos servicios. Si tienes los conocimientos
  técnicos y el hardware necesarios para realizar una redirección DNS, puedes
  usar esta alternativa local:

  [![Repositorio GitHub de la alternativa local](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)

  [![Enlace directo a la alternativa local en Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- La contraseña no se guarda, pero sí el token de acceso. Protege los archivos
  y las copias de seguridad de Home Assistant.
- Es un proyecto comunitario; no se han verificado todas las combinaciones de
  caldera, termostato y firmware.
- No están disponibles el control del relé de la caldera ni la consulta del
  historial de alarmas.
- La interfaz de Home Assistant está traducida al inglés, español, italiano,
  griego, polaco y rumano.

Para conocer los servicios, los límites del protocolo y las instrucciones de
prueba, consulta la [referencia técnica](docs/TECHNICAL.md) (en inglés).

## Solución de problemas

- **Credenciales no válidas:** comprueba el usuario y la contraseña de Ferroli
  Connect y vuelve a intentarlo. Si ya está configurada, completa la solicitud
  de reautenticación de Home Assistant.
- **No se encontraron dispositivos:** comprueba que la cuenta tenga un
  dispositivo registrado y visible en la aplicación Ferroli Connect.
- **Entidades no disponibles:** comprueba la conexión a Internet de Home
  Assistant y que se pueda acceder al dispositivo mediante Ferroli Connect.
  La disponibilidad puede variar según los datos que comunique el dispositivo.
- **Se rechaza un comando:** comprueba que la opción de control correspondiente
  esté activada.

Para informar de un problema, abre una
[incidencia en GitHub](https://github.com/SiriosDev/ha-ferroli-connect/issues)
e indica el modelo de la caldera y las versiones de Home Assistant y de la
integración. Elimina las contraseñas, los tokens y las credenciales de los
registros antes de compartirlos. Elige la plantilla de issue adecuada y
consulta la [guía de contribución](CONTRIBUTING.md) antes de abrir una pull request.

## Uso de IA

La fase de ingeniería inversa de esta integración se llevó a cabo por completo
con asistencia de IA y sin supervisión humana específica. También se utilizó
IA para investigar fuentes y documentación, redactar mensajes de commit y
ayudar a escribir código durante el desarrollo. Los resultados del protocolo
pueden ser incompletos o específicos de ciertos dispositivos; trata con
cautela los comportamientos no verificados, compruébalos con hardware
compatible cuando sea posible e informa de discrepancias mediante una issue.

## Licencia y marcas

Ferroli Connect Cloud se distribuye bajo la [licencia MIT](LICENSE).

## Aviso legal

Ferroli, Ferroli Connect, Topband y MXCHIP son marcas comerciales o marcas registradas de sus respectivos propietarios.

Ferroli Connect Cloud es un proyecto independiente, de código abierto y desarrollado por la comunidad. No está afiliado, respaldado, patrocinado ni asociado oficialmente con Ferroli, Topband, MXCHIP ni ninguna de sus filiales.

Todas las marcas comerciales, logotipos, nombres de productos y marcas mencionados en este proyecto son propiedad de sus respectivos titulares y se utilizan únicamente con fines de identificación y compatibilidad.

El uso de estas marcas no implica ninguna asociación, respaldo ni autorización por parte de sus respectivos propietarios.

Los colaboradores y mantenedores de este proyecto no se hacen responsables de problemas, daños ni responsabilidades a personas o bienes que puedan derivarse del uso de esta integración. Se recomienda a los usuarios actuar con precaución y seguir la documentación y las directrices oficiales de Ferroli, técnicos profesionales y otras partes pertinentes al utilizar esta integración.
