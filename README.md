# Lo que hemos pescado

Cuaderno de capturas de pesca. PWA estática, sin backend: funciona sin conexión y sincroniza con Google Drive.

## Estructura
| Archivo | Qué es |
|---|---|
| `index.html` | La app entera (HTML + CSS + JS, sin dependencias ni build obligatorio). Lleva los datos iniciales embebidos. |
| `sw.js` | Service worker: cachea la app y las fuentes para uso offline. Sube `V` al publicar cambios (ahora `lqhp-v9`). |
| `manifest.webmanifest`, `icon*` | Instalación como app ("Añadir a pantalla de inicio"). |
| `tools/index.template.html` | Fuente de `index.html` sin los datos iniciales. |
| `tools/transform.py` | Conversión de la hoja original (.ods → CSV → `seed.json`) con normalización de valores. |
| `tools/build.py` | Inserta `seed.json` en la plantilla y regenera `index.html`. |

## Publicar
Settings → Pages → Deploy from a branch → `main` / root. URL: `https://<usuario>.github.io/<repo>/`.
Ese origen (`https://<usuario>.github.io`) es el que va en "Orígenes de JavaScript autorizados" del ID de cliente OAuth.

## Modelo de datos (localStorage `lqhp.v1`, y `lo-que-hemos-pescado.json` en Drive)
- `jornadas[]`: id, fecha, lugar, entorno, momento, tiempo, luna, temperatura?, momentoMar?, viento?, fuerzaViento?, notas?, horaInicio? ("HH:MM"), horaFin?, lat?, lon?
- `capturas[]`: id, jornadaId, createdAt? (ms: hora a la que se apuntó), quien, pez, cantidad, tamano, pesoG?, longitudCm?, cana, senuelo | cebo, detalle?
- `jornadas[].revisado?`: si es `true`, la jornada no cuenta como pendiente en Revisión aunque le falten datos.
- Todos los registros: `updatedAt` (ms) y `deleted` (borrado lógico). La sincronización fusiona por id: gana el `updatedAt` mayor.

## Revisión
Pestaña que lista las jornadas con datos sin rellenar (lugar, fecha y solo los campos vacíos, de la jornada y de sus capturas) para completarlos ahí mismo. Cada jornada muestra en la lista una marca «Faltan N». Cuentan siempre los obligatorios; los opcionales (temperatura, momento del mar —solo en Mar/Puerto—, viento, fuerza, peso, longitud) se pueden excluir del recuento desde la propia pestaña.

## Cruce con Pesca Galicia
Para que Pesca Galicia pueda sacar conclusiones (pantalla «Conclusiones»), cada jornada guarda:
- **Hora de inicio y de fin**. El inicio se rellena con la hora actual al crear una jornada de hoy; el fin, al pulsar «Terminar» si está vacío.
- **Posición** (botón «📍 Guardar mi posición»). Si el lugar ya tiene posición en otra jornada, se copia sola.
- **Salidas sin capturas**: empieza la jornada y pulsa «Terminar» sin apuntar nada. Son imprescindibles para saber qué condiciones no funcionan.
**Condiciones automáticas.** Al crear o editar una jornada, la app rellena por defecto lo que puede, marcado con la etiqueta «auto»:
- **Momento**, por la hora de inicio (o la actual) y la salida y puesta del sol, calculadas en el móvil (sin red).
- **El tiempo, temperatura, dirección y fuerza del viento**, de Open-Meteo para la posición, la fecha y la hora (sin clave; para fechas de hace más de ~3 meses, su archivo histórico).
- **Momento del mar** (solo Mar y Puerto), de las pleamares y bajamares del nivel del mar de Open-Meteo, con +30 min de corrección como en Pesca Galicia.
- La **luna** ya se marcaba sola por la fecha.

Se rellena al abrir una jornada nueva, al guardar la posición, al cambiar la fecha, la hora o el entorno, y con el botón «☁️ Rellenar condiciones». Solo toca campos vacíos o los que puso ella misma: lo que cambies a mano no se vuelve a tocar. Sin posición solo se calcula el momento; sin conexión, nada.

El CSV añade al final las columnas Hora inicio, Hora fin, Latitud, Longitud y Hora captura.

`tools/index.template.html` se regeneró desde `index.html` (estaba desactualizada: le faltaba la pestaña Revisión). Si vuelves a usar `tools/build.py`, edita antes la plantilla.

## Invitaciones
La app solo deja entrar a quien tenga una invitación. Las invitaciones se crean y se anulan desde Pesca Galicia (engranaje → Invitaciones). Esta app lee el mismo `invitaciones.json` del repositorio de Pesca Galicia: está en `INV_FILE` (`/pesca_galicia/invitaciones.json`); cámbialo si ese repositorio se llama distinto. Las dos apps están en el mismo dominio `github.io`, así que una invitación para las dos activada en Pesca Galicia vale también aquí, y el dueño entra siempre. Sin `invitaciones.json` la app está abierta.
