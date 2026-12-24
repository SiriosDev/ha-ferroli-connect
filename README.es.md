# Ferroli Connect para Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect" width="300">
</p>

<p align="center"><strong>Telemetría en la nube y controles protegidos para sistemas Ferroli Connect.</strong></p>

<p align="center"><a href="README.md">🇬🇧 English</a> · <a href="README.fr.md">🇫🇷 Français</a></p>

> **Integración comunitaria no oficial.** No está afiliada ni respaldada por Ferroli. Utiliza los servicios cloud de Ferroli Connect y un protocolo reconstruido a partir de su aplicación Android.

## Qué incluye

- Instalación guiada mediante HACS y configuración de la cuenta.
- Entidad `climate` del termostato con temperatura actual, consigna, modos Heat/Off y atributos nativos de Home Assistant.
- Telemetría de caldera por MQTT, con consulta HTTPS de respaldo.
- Temperaturas y consignas de calefacción/ACS, modulación, actividad del quemador, presión de agua y códigos de error cuando están disponibles.
- Diagnóstico de gateway: señal Wi-Fi y firmware.
- Modelo y número de serie de la caldera cuando la nube de Ferroli los devuelve.
- Controles opcionales de consigna de calefacción y ACS con confirmación mediante lectura posterior.

## Instalación rápida

1. Instala **Ferroli Connect** desde HACS.
2. Reinicia Home Assistant.
3. Ve a **Ajustes → Dispositivos y servicios → Añadir integración**.
4. Busca **Ferroli Connect**, inicia sesión y selecciona el dispositivo.
5. Mantén los controles desactivados hasta confirmar que la telemetría es estable.

Como alternativa, añade `https://github.com/netcraker01/ha-ferroli-connect` en HACS como repositorio personalizado de tipo **Integration**.

## Entidades

| Entidad | Plataforma | Función |
| --- | --- | --- |
| Termostato de habitación | `climate` | Temperatura, consigna efectiva y modos Heat/Off |
| Calefacción activa | `binary_sensor` | Actividad de la caldera |
| Temperaturas de calefacción y ACS | `sensor` | Temperaturas actuales |
| Modulación | `sensor` | Porcentaje de modulación |
| Presión de agua | `sensor` | Presión comunicada por la caldera |
| Código de error | `sensor` | Código bruto/display cuando existe |
| Diagnóstico del gateway | `sensor` | Señal Wi-Fi y firmware |
| Metadatos de caldera | `sensor` | Modelo y número de serie si la nube los proporciona |
| Consignas de calefacción y ACS | `sensor`, `number` opcional | Lectura y controles protegidos |

Las entidades `number` solo aparecen después de activar la opción de seguridad de consignas de caldera.

## Seguridad y limitaciones

- La telemetría es de solo lectura por defecto.
- Los cambios requieren activación explícita y estado reciente conocido.
- No se actualiza el estado de forma optimista: cada escritura necesita confirmación por telemetría.
- No se adivinan datos incompletos de la nube. Si Ferroli devuelve el modelo o número de serie vacío, esas entidades permanecen no disponibles.
- No están implementados el programa semanal 7×48, las bandas horarias, el control del relé principal ni los modos ACS/verano.

Rangos: habitación 5–35 °C, calefacción 25–85 °C y ACS 30–65 °C. Las consignas de caldera usan pasos de 1 °C.

## Privacidad y solución de problemas

La contraseña se usa para iniciar sesión y reautenticar, pero no se guarda. Home Assistant almacena usuario, token, identificadores y metadatos seleccionados en la entrada de configuración. Protege los archivos y copias de seguridad de Home Assistant.

Para activar logs:

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

Si una entidad no está disponible, comprueba el acceso HTTPS/MQTT y los logs de la integración. Si faltan modelo o número de serie, la nube de Ferroli puede estar devolviendo esos campos vacíos.

## Compatibilidad

La versión actual se validó con Home Assistant Core 2026.12.x. La compatibilidad depende de la cuenta, el receptor y los datos que devuelva Ferroli; no todos los modelos han sido verificados.

## Desarrollo y licencia

Los tests locales cubren codec, paquetes, entidades y controles sin contactar con la nube. Consulta [README.md](README.md) para las instrucciones técnicas de desarrollo. Licencia [MIT](LICENSE).
