# Lo que hemos pescado

Cuaderno de capturas de pesca. PWA estática, sin backend: funciona sin conexión y sincroniza con Google Drive.

## Estructura
| Archivo | Qué es |
|---|---|
| `index.html` | La app entera (HTML + CSS + JS, sin dependencias ni build obligatorio). Lleva los datos iniciales embebidos. |
| `sw.js` | Service worker: cachea la app y las fuentes para uso offline. Sube `V` al publicar cambios (ahora `lqhp-v16`). Cambia a la vez `VERSION` en `index.html` (ahora `16 (14 dic 2026)`), que es lo que se ve en Datos → «Versión de la app». |
| `manifest.webmanifest`, `icon*` | Instalación como app ("Añadir a pantalla de inicio"). |
| `tools/index.template.html` | Fuente de `index.html` sin los datos iniciales. |
| `tools/transform.py` | Conversión de la hoja original (.ods → CSV → `seed.json`) con normalización de valores. |
| `tools/build.py` | Inserta `seed.json` en la plantilla y regenera `index.html`. |

## Publicar
Settings → Pages → Deploy from a branch → `main` / root. URL: `https://<usuario>.github.io/<repo>/`.
Ese origen (`https://<usuario>.github.io`) es el que va en "Orígenes de JavaScript autorizados" del ID de cliente OAuth.

## Modelo de datos (localStorage `lqhp.v1`, y `lo-que-hemos-pescado.json` en Drive)
- `jornadas[]`: id, fecha, lugar, entorno, momento, tiempo, luna, temperatura?, momentoMar?, mareaRef?, mareaSent?, mareaMin?, mareaAprox?, viento?, vientoGrados?, fuerzaViento?, orientacion?, vientoCosta?, tipoPesca?, notas?, horaInicio? ("HH:MM"), horaFin?, lat?, lon?
  - `entorno`: Embalse, Río, Mar, Puerto o Embarcación. Embarcación tiene momento del mar, pero no «Mirando al mar hacia» ni viento respecto a la costa.
  - `tipoPesca`: lista, se pueden marcar varios (solo se pone al editar o en Revisión; con o sin capturas). En el Análisis y en Conclusiones una jornada con varios tipos cuenta en cada uno; en el CSV van unidos con « + ». Opciones según el entorno: Río → Mosca, Spinning, Fondo, Flotador; Embalse → Carpfishing, Spinning; Mar → Surfcasting, Spinning, Flotador, Jigs; Puerto → Eging, Flotador, Metralleta, Fondo, Jigs; Embarcación → Curricán, Jigging. Si se cambia el entorno, se quitan los tipos que no valen para el nuevo.
  - `momento`: Amanecer, Mañana, Mediodía, Tarde, Anochecer o Noche.
  - `tiempo`: Despejado, Nubes y claros, Cubierto, Lluvioso, Tormenta o Niebla.
  - `luna`: porcentaje iluminado, de 0 (nueva) a 100 (llena), calculado por la fecha.
  - Momento del mar (solo Mar y Puerto): `mareaRef` (Pleamar/Bajamar, la más cercana), `mareaSent` (Antes/Después), `mareaMin` (minutos) y `momentoMar` (texto, p. ej. «30 min antes de la pleamar»). Los datos antiguos, que solo decían «60'/120' antes/después», quedan como aproximados (`mareaAprox`: `<1h`, `1-2h`, `>2h`).
  - `orientacion`: grados hacia los que se mira al mar desde ese sitio (brújula del móvil o elegido a mano; se recuerda por lugar). `vientoCosta`: De frente, De espalda, De lado (izquierda) o De lado (derecha), según la dirección del viento (`viento`, y `vientoGrados` si viene de Open-Meteo) respecto a esa orientación.
  - Al abrir la app, los datos con el formato antiguo se convierten solos (también los que llegan de Drive o de una copia): Media mañana → Mañana, Media tarde → Tarde, Noche 1ª/2ª parte → Noche; la luna antigua se sustituye por el porcentaje de su fecha.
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
**Crear una jornada** pide solo fecha, lugar, entorno, hora de inicio (la actual por defecto), hora de fin y posición (se toma sola si el móvil ya dio permiso). El resto de condiciones **se guarda solo** al pulsar «Empezar a apuntar capturas» o «Guardar jornada sin capturas», y se cambia en **Editar**. Si no hay conexión, se guardan el momento y la luna y el resto se completa solo al volver la cobertura (si no, aparece en Revisión).

**Salidas sin capturas:** botón «Guardar jornada sin capturas» al crear la jornada, o empezar y pulsar «Terminar» sin apuntar nada. Cuentan en el Análisis («N sin capturas» en el total de jornadas y en piezas por jornada) y salen en el CSV como una fila sin pez.

**Condiciones automáticas.** Al guardar una jornada nueva, y al editar una que tenga campos vacíos, la app rellena lo que puede (al editar, marcado con la etiqueta «auto»):
- **Momento**, por la hora de inicio (o la actual) y la salida y puesta del sol, calculadas en el móvil (sin red).
- **El tiempo, temperatura, dirección y fuerza del viento**, de Open-Meteo para la posición, la fecha y la hora (sin clave; para fechas de hace más de ~3 meses, su archivo histórico).
- **Momento del mar** (solo Mar y Puerto), de las pleamares y bajamares del nivel del mar de Open-Meteo, con +30 min de corrección como en Pesca Galicia.
- La **luna** ya se marcaba sola por la fecha.

Se rellena al abrir una jornada nueva, al guardar la posición, al cambiar la fecha, la hora o el entorno, y con el botón «☁️ Rellenar condiciones». Solo toca campos vacíos o los que puso ella misma: lo que cambies a mano no se vuelve a tocar. Sin posición solo se calcula el momento; sin conexión, nada.

El CSV añade al final las columnas Hora inicio, Hora fin, Latitud, Longitud, Hora captura, Marea: referencia, Marea: antes o después, Marea: minutos, Mirando al mar hacia (°), Viento respecto a la costa y Tipo de pesca.

`tools/index.template.html` se regeneró desde `index.html` (estaba desactualizada: le faltaba la pestaña Revisión). Si vuelves a usar `tools/build.py`, edita antes la plantilla.

## Invitaciones
La app solo deja entrar a quien tenga una invitación. Las invitaciones se crean y se anulan desde Pesca Galicia (engranaje → Invitaciones). Esta app lee el mismo `invitaciones.json` del repositorio de Pesca Galicia: está en `INV_FILE` (`/pesca_galicia/invitaciones.json`); cámbialo si ese repositorio se llama distinto. Las dos apps están en el mismo dominio `github.io`, así que una invitación para las dos activada en Pesca Galicia vale también aquí, y el dueño entra siempre. Sin `invitaciones.json` la app está abierta. Si la invitación tiene plazo para activarla, se comprueba al abrirla por primera vez en un móvil; una invitación para las dos apps ya activada en Pesca Galicia vale aquí aunque haya pasado el plazo.
