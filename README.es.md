# 🔥 Ferroli Connect para Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect Community Integration" width="700">
</p>

<p align="center"><strong>Integra tu termostato y caldera Ferroli Connect en un panel claro y seguro de Home Assistant.</strong></p>

<p align="center"><a href="README.md">🇬🇧 English</a> · <a href="README.fr.md">🇫🇷 Français</a></p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?style=for-the-badge&label=LATEST%20RELEASE" alt="Última release">
  <img src="https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge" alt="Licencia MIT">
</p>

> **Integración comunitaria no oficial.** No está afiliada ni respaldada por Ferroli. Utiliza los servicios cloud de Ferroli Connect y un protocolo reconstruido a partir de su aplicación Android.

<p align="center"><img src="docs/architecture.svg" alt="Arquitectura de Ferroli Connect" width="100%"></p>

## ✨ Qué puedes hacer

Conecta tu cuenta Ferroli con Home Assistant y consulta habitación, caldera y gateway desde un mismo lugar:

| Área | Incluye |
| --- | --- |
| **Habitación** | Temperatura actual, consigna efectiva, modo Heat/Off y atributos nativos |
| **Caldera** | Temperaturas y consignas de calefacción/ACS, modulación, actividad, presión y errores |
| **Gateway** | Señal Wi-Fi, firmware, metadatos, reconexión MQTT y consulta HTTPS de respaldo |
| **Controles** | Consignas opcionales, validadas antes de enviar y confirmadas mediante lectura posterior |

<p align="center"><img src="docs/entity-map.svg" alt="Mapa de entidades Ferroli Connect" width="100%"></p>

## 🚀 Instalación

### Opción 1 — Home Assistant / HACS

1. Abre **HACS** en Home Assistant.
2. Busca **Ferroli Connect**.
3. Pulsa **Descargar** y reinicia Home Assistant.

### Opción 2 — Repositorio personalizado

Si no aparece en HACS, añade `https://github.com/netcraker01/ha-ferroli-connect` como repositorio personalizado de categoría **Integration**. Descarga la integración y reinicia Home Assistant.

### Opción 3 — Instalación manual

1. Descarga la última [release de GitHub](https://github.com/netcraker01/ha-ferroli-connect/releases).
2. Copia `custom_components/ferroli_connect` en la carpeta `custom_components` de Home Assistant.
3. Reinicia Home Assistant.

## ⚙️ Configuración

1. Ve a **Ajustes → Dispositivos y servicios → Añadir integración**.
2. Busca **Ferroli Connect**.
3. Introduce usuario y contraseña.
4. Selecciona el dispositivo.
5. Mantén los controles desactivados hasta confirmar que la telemetría es estable.

La contraseña se usa para iniciar sesión y reautenticar, pero no se guarda. Home Assistant almacena usuario, token, identificadores y metadatos seleccionados. Protege la configuración y las copias de seguridad.

## 📊 Entidades de monitorización

| Entidad | Plataforma | Información |
| --- | --- | --- |
| Termostato de habitación | `climate` | Temperatura, consigna y estado Heat/Off |
| Calefacción activa | `binary_sensor` | Actividad de la caldera |
| Temperaturas de calefacción/ACS | `sensor` | Temperaturas actuales |
| Modulación | `sensor` | Porcentaje de modulación |
| Presión de agua | `sensor` | Presión comunicada por la caldera |
| Código de error | `sensor` | Código bruto/display cuando existe |
| Diagnóstico del gateway | `sensor` | Señal Wi-Fi y firmware |
| Metadatos de caldera | `sensor` | Modelo y número de serie si Ferroli los devuelve |
| Consignas | `sensor` | Valores confirmados por lectura |

Los identificadores los asigna Home Assistant. Si Ferroli no proporciona un valor, permanece no disponible: no se inventan datos.

## 🎛️ Controles con autorización explícita

Añadir la integración solo activa lecturas. En **Configurar** puedes activar por separado:

- Temperatura y modo Heat/Off del termostato.
- Consignas de calefacción y ACS.

Cada escritura valida el estado actual y el rango permitido, envía el comando y actualiza Home Assistant solo después de recibir una lectura coincidente.

Rangos: habitación **5–35 °C**, calefacción **25–85 °C** y ACS **30–65 °C**. Las consignas de caldera usan pasos de 1 °C. El relé principal no se expone.

## 🛡️ Seguridad, privacidad y límites

- La telemetría es de solo lectura por defecto.
- Los paquetes desconocidos y metadatos incompletos se rechazan.
- MQTT utiliza TLS y renueva las credenciales tras reconectar.
- No están implementados el programa semanal 7×48 ni sus bandas horarias.
- No se expone el relé de caldera ni el control de modo ACS/verano.
- Modelo y número de serie quedan no disponibles si Ferroli devuelve esos campos vacíos.
- La compatibilidad depende del receptor, cuenta y datos de Ferroli; no todos los modelos han sido verificados.

## 🧰 Solución de problemas

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

| Síntoma | Acción |
| --- | --- |
| `invalid_auth` | Comprueba las credenciales y reautentica |
| `no_devices` | Confirma que la cuenta tiene un dispositivo visible |
| Entidades no disponibles | Comprueba HTTPS/MQTT y los logs |
| Modelo/serie no disponibles | La nube puede devolver esos campos vacíos |
| Escritura rechazada | Activa la opción de seguridad y confirma la telemetría |

Abre un issue con versiones y logs sin secretos. Nunca compartas contraseñas, tokens ni credenciales MQTT.

## 🧪 Desarrollo y contribución

Los tests son offline y no contactan con Ferroli cloud ni MQTT:

```bash
python3 -m pytest -q
```

Se aceptan informes, mejoras de documentación y evidencias de protocolo verificables. Licencia [MIT](LICENSE).

## ⚠️ Aviso

Verifica siempre los cambios críticos en el equipo físico y sigue la documentación oficial de Ferroli y las indicaciones de un técnico cualificado.
