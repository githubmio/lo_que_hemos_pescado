# Lo que hemos pescado

Cuaderno de capturas de pesca. PWA estática, sin backend: funciona sin conexión y sincroniza con Google Drive.

## Estructura
| Archivo | Qué es |
|---|---|
| `index.html` | La app entera (HTML + CSS + JS, sin dependencias ni build obligatorio). Lleva los datos iniciales embebidos. |
| `sw.js` | Service worker: cachea la app y las fuentes para uso offline. Sube `V` al publicar cambios (ahora `lqhp-v21`). Cambia a la vez `VERSION` en `index.html` (ahora `21 (25 dic 2026)`), que es lo que se ve en Datos → «Versión de la app». |
| `manifest.webmanifest`, `icon*` | Instalación como app ("Añadir a pantalla de inicio"). |
| `tools/index.template.html` | Fuente de `index.html` sin los datos iniciales. |
| `tools/transform.py` | Conversión de la hoja original (.ods → CSV → `seed.json`) con normalización de valores. |
| `tools/build.py` | Ya no se usa (desde la versión 17). |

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

## Lo pescado es privado (versión 17)

Hasta la versión 16 los datos importados del Excel iban **dentro de `index.html`**, que es pública: cualquiera con la dirección (invitado o no) podía verlos. Desde la versión 17:

- `index.html` **no lleva datos**. `tools/seed.json` se ha quitado del paquete: bórralo también del repositorio.
- El dueño publica lo pescado **cifrado** (AES-256-GCM) en `datos.json`, desde *Datos › Compartir lo pescado con tus invitados*. Con la llave de GitHub de Pesca Galicia (con acceso también a este repositorio) se sube sola; si no, se descarga y se sube a mano a la raíz del repositorio.
- La **llave de datos** se crea en el móvil del dueño, se guarda junto a sus llaves (`pg.invAdmin.dataKey`) y va en la «Copia de las llaves». Si el dueño borra el navegador y restaura la copia, la app recupera lo suyo desde `datos.json`.
- Solo las invitaciones creadas con **«Puede ver lo pescado»** (casilla nueva en Pesca Galicia › Invitaciones) llevan la llave de datos: esas personas ven lo publicado (marcado como `comp:1`) junto a lo suyo.
- El resto de invitados ve la app **vacía**: al abrirla se borra de su móvil lo del dueño que tuviera de versiones anteriores (`OLD_SEED_IDS` y los ids de `datos.json`), y no vuelve a entrar ni desde Drive ni desde una copia (`lqhp.blocked`).
- Anular la invitación de alguien le cierra la app. Si además quieres que no pueda leer publicaciones futuras aunque guarde el enlace, haría falta cambiar la llave de datos (no está hecho).

## Recorrido con GPS (versión 19)

Al empezar a apuntar capturas (solo jornadas de hoy) hay una casilla **«Registrar recorrido (km)»**; también se puede empezar desde la jornada activa con «📍 Registrar recorrido». Si el móvil no da la posición, no hay permiso o el GPS está apagado, avisa y la jornada sigue sin recorrido.

- **Con la app abierta** graba con `watchPosition` (alta precisión) y mantiene la pantalla encendida (Wake Lock). Filtros: descarta lecturas de más de 40 m de error y saltos imposibles (más de 250 km/h), y no suma movimientos menores de 10 m o del error del GPS (el «baile» estando quieto).
- **Con la pantalla apagada** el navegador no da posiciones: al volver se une el último punto con el nuevo en línea recta (tramo «hueco») y el modo se deduce por su velocidad media (< 6 km/h caminar, < 10 correr, si no vehículo). El recorrido queda marcado como «con huecos».
- **Modo de cada tramo** por la velocidad (mediana de ±45 s): caminar < 7 km/h, correr 7–16, vehículo > 16.
- **Calorías**: MET según la velocidad (caminar 2,8–5; correr 8,3–12,8) × peso × horas en movimiento, solo caminando o corriendo. El peso se pone en Datos y solo se guarda en ese móvil (`st.peso`). Orientativo: ±20–30 %.
- Se guarda en la jornada `recorrido`: `km`, `min` (por modo), `kcal`, `peso`, `huecos`, `kmHuecos`, `completo`, `desde`, `hasta`, `ruta` (polilínea codificada y simplificada a 6 m) y `seg` (tramos de la ruta: `c` caminar, `r` correr, `v` vehículo; con `h`, hueco).
- Mientras graba, el estado está en `lqhp.track`; si se cierra la app, al abrirla sigue grabando (o guarda el recorrido si la jornada ya no está activa). «Terminar» y «Otro momento» lo guardan.
- **Editar jornada** muestra el recorrido y permite pasar km de un modo a otro (los minutos y las calorías se recalculan). **Ver ruta** dibuja el recorrido en un mapa (Leaflet de cdnjs y OpenStreetMap; hace falta conexión), con colores por modo y los huecos discontinuos.
- El CSV añade: Km caminando, Km corriendo, Km en vehículo, Minutos en movimiento, Kcal y Recorrido completo.
- La ruta va con la jornada: también a Drive y a lo pescado compartido (`datos.json`), así que la ve quien tenga permiso para ver lo pescado.

## Todo automático, «Cambiar de sitio», sitio por GPS y tormentas (versión 20)

- **Posición sola**: al abrir «Nueva jornada» se pide la posición sin pulsar nada (el botón queda como «Actualizar posición»). Cada **captura** guarda su posición (la última del recorrido si es reciente o una lectura nueva del GPS) y, si la jornada no tenía posición, se la pone.
- **Condiciones de cada captura** (`captura.cond`): hora, momento, tiempo, temperatura, viento (dirección, km/h y rachas), presión, luna, marea (pleamar o bajamar más cercana, minutos y si sube o baja) y tormenta (`aquí` o `cerca`). Se ven bajo cada captura y van al CSV.
- **Condiciones de todo el rato** (`jornada.rango`), al cerrar el sitio («Cambiar de sitio», «Terminar jornada» o «Guardar jornada sin capturas»): tramos de marea (bajando/subiendo con horas) y pleamares/bajamares dentro del rato, temperatura mínima y máxima, cambios de dirección del viento con el máximo y las rachas, tiempos, presión al principio y al final, y tormenta. Se ven en Jornadas y van al CSV.
- Sin conexión, todo esto queda pendiente (`st.condPend`) y se rellena al volver la cobertura.
- **«Cambiar de sitio»** (antes «Otro momento») cierra el sitio y abre «Nuevo sitio». **El recorrido no se corta**: sigue grabando entre sitios (barra «Salida en curso») hasta **«Terminar jornada»** (o «Terminar salida»). Se guarda entero en el primer sitio; todos los sitios quedan unidos por `salidaId` y muestran «Salida: X km». El mapa marca cada sitio (📍) y cada captura con posición.
- **Sitio por GPS**: si ya pescasteis a menos de 300 m, se proponen ese lugar y su entorno; si no, OpenStreetMap (Overpass): puerto, pantalán o dique → Puerto; playa → Mar; embalse → Embalse; río → Río; costa → Mar; con su nombre y el pueblo cercano. No se pisa lo escrito a mano. «Embarcación» hay que elegirla.
- **Tormenta**: previsión de Open-Meteo en el punto y en 4 puntos a ~20 km (código de tiempo 95–99). Con la jornada en marcha y la app abierta, cada 10 minutos mira las próximas 3 horas y avisa (aviso en pantalla, vibración y notificación si se dio permiso). Es una previsión de modelo, no rayos detectados.
- **Señuelos**: se ofrecen siempre «Vinilo S», «Vinilo M», «Vinilo L» y «Vinilo XL»; «Vinilo río» ya no se ofrece (lo guardado no se cambia).
- **Peces**: al tocar el campo se ven todos los ya capturados con cuántas veces (agrupando mayúsculas y tildes), y se puede escribir uno nuevo.
- **Tipo de pesca**: Spinning también en Puerto y Embarcación.
- **Cuenta de Google**: al conectar, se guarda el correo (`st.email`) y se pasa como `login_hint`, así Google no vuelve a preguntar qué cuenta usar. «Desconectar» lo olvida.

## Estrella de «jornada muy buena» y ventanas nuevas (versión 21)

- **Estrella** (`jornada.estrella: true`): se pone o se quita en la jornada en marcha («☆ Muy buena»), en Jornadas (botón en el detalle) y al editar (casilla «★ Jornada muy buena»). En la lista sale ★ junto al lugar y hay un filtro «★ Muy buenas (n)».
- **Análisis**: dimensión nueva «Estrella» (★ Muy buena / Sin estrella) para agrupar, cruzar y filtrar, y una tarjeta «★ Jornadas muy buenas» con lo que más se repite en ellas frente a todas las jornadas del periodo (día de la semana, luna, marea, tiempo, entorno, momento, lugar…), sus peces y sus señuelos o cebos, y el botón «Analizar solo las ★». El CSV añade «Jornada muy buena (★)».
- **Ventanas** (hoja de abajo): fondo desenfocado, asa, cabecera fija con el botón de cerrar, botones fijos abajo, animación al abrir; las confirmaciones salen como una tarjeta centrada.

## Cierre obligatorio, luz, MeteoGalicia, notas y previsión enlazada (versión 22)

- **Al cerrar cada sitio** («Cambiar de sitio», «Terminar jornada» o «Guardar jornada sin capturas») se pide, obligatorio, qué tipos de pesca hicisteis (varios a la vez, también los que no dieron nada): Surfcasting, Spinning, Boya, Eging, Fondo, Metralleta (más Jigs, Jigging, Curricán, Mosca o Carpfishing según el entorno). Y unas notas opcionales: por qué crees que se pescó o no. «Flotador» pasa a llamarse «Boya» (los datos antiguos se cambian solos).
- **Luz en cada captura** (`captura.luz`, calculada en el móvil, sin red): fase (alba, amanecer, mañana, mediodía, tarde, atardecer, oscurecer, noche) según la altura del sol, minutos respecto a la salida o la puesta, horas de luz del día y estación. Las capturas antiguas con hora la calculan al vuelo.
- **Marea en cada captura**: como en la 20 (`captura.cond.mar`: «10 min antes de la pleamar», subiendo/bajando). Si Pesca Galicia tiene la clave de **MeteoGalicia** (en sus Ajustes de este móvil o en su `config.js`), las mareas de hoy salen de MeteoGalicia; si no hay clave o falla, de Open-Meteo, sin avisos.
- **Mar de los 3 días antes** (`jornada.olaPrev`): ola máxima de los 3 días anteriores (Open-Meteo Marine), para ver si había temporal o mar de fondo.
- **Análisis**: datos nuevos para agrupar («Luz al capturar», «Respecto al sol», «Marea al capturar», «Estación del año», «Mar los 3 días antes», «Temas de las notas») y la tarjeta «Por qué se pescó (o no)», que busca temas en las notas (temporal, agua tomada, algas, lluvia, viento, gente, picadas…) y compara esas jornadas con todas.
- **Previsión de Pesca Galicia en la jornada** (`jornada.pgPrev`): botón «Hacer la previsión» (abre Pesca Galicia en ese punto y la guarda) y se enlaza sola la previsión de ese día hecha a menos de 5 km. «Ver la previsión» la abre en Pesca Galicia tal como era.
- **Quién tiene acceso** (Datos, solo el dueño): lista de las invitaciones de Pesca Galicia de este móvil: quién ve lo pescado, quién tiene la app vacía y cuáles están anuladas.
- Arreglado: la lista de «Ya capturados» del pez se veía montada; los avisos largos mostraban un botón «Deshacer» que no hacía nada.

## Copia de la previsión en la jornada, copias mensuales y clave para importar (versión 23)

- **La jornada guarda su propia copia de la previsión de Pesca Galicia**: entera y comprimida (`jornada.pgPrev.gz`, unos 10–12 kB) y un resumen (`jornada.pgPrev.res`). Va con la copia de Drive y con lo compartido, así que se puede ver dentro de un año aunque Pesca Galicia ya no la tenga. «Ver la previsión» abre Pesca Galicia con esa copia, con el día de la jornada.
- Las jornadas enlazadas antes copian la previsión solas si todavía está en Pesca Galicia de ese móvil.
- **Previsto / Lo que pasó** (detalle de la jornada): viento, oleaje, temperatura, cielo y lluvia, presión, mareas, temporal previo y pesca (nota prevista y mejor franja frente a las piezas y sus horas).
- **Copias mensuales automáticas en Drive**: en la subcarpeta «Copias mensuales» se guarda `Lo que hemos pescado copia aaaa-mm.json`, una por mes (se actualiza una vez al día durante ese mes).
- **Importar una copia pide la clave** (`admin`). Es solo para evitar un toque por error: no es una protección real, porque el código de la web es público.

## Buscar jornadas, fechas permitidas y ID de Google compartido (versión 24)

- **Jornadas**: filtros «Desde», «Hasta» y «Lugar». El lugar se elige solo entre los ya guardados, agrupados aunque estén escritos con distintas mayúsculas o tildes, con el número de jornadas de cada uno. Se ve el total de jornadas y piezas que cumplen el filtro.
- **Fechas**: no se pueden guardar jornadas posteriores a hoy. Las de años anteriores solo con la clave (`admin`), que vale hasta cerrar la app.
- **Río**: nuevo tipo de pesca «Ninfa».
- **Previsto / Lo que pasó** sale plegado; se abre al tocarlo.
- **ID de cliente de Google**: si el campo está vacío, se usa el de Pesca Galicia (sus Ajustes o su `config.js`), y Pesca Galicia usa el de aquí si no tiene uno.

## Estadísticas, ir a la jornada desde Análisis y «Cancelar» (versión 25)

- **Análisis** tiene dos pestañas: **Estadísticas** (nueva) y **Explorar y cruzar** (lo de antes). Las dos usan los mismos filtros: búsqueda, fechas, periodo y el nuevo **Lugar donde habéis pescado** (lista agrupada de todos los lugares con sus jornadas y piezas).
- **Estadísticas**: cifras clave, «Lo más destacado» y tablas por grupos:
  - Cuándo: hora de las capturas (gráfico de 24 h y las 2 mejores horas seguidas), luz al capturar, respecto a la salida/puesta del sol, momento del día.
  - Mar y luna: marea al capturar, coeficiente de marea (estimado por la luna y el sol), periodo solunar (mayor ±1 h del paso de la luna, menor ±30 min de su salida/puesta), luna, oleaje ese día, mar los 3 días antes.
  - Tiempo: presión al capturar, presión durante la jornada (subiendo/estable/bajando), viento y dirección al capturar.
  - Cómo y dónde: tipo de pesca, especies con su récord, lugares, entorno.
  - Fechas: resumen por meses (con totales por año y la mejor jornada de cada mes), estación, día de la semana.
  - Las tablas «por piezas» dicen cuándo salieron las capturas; las tablas «por jornada» cuentan también las salidas sin capturas (piezas por jornada y % con capturas). En gris, grupos con pocas jornadas. Tocar una fila abre esas capturas en «Explorar».
- **Mayor pieza, pieza más larga y mejor jornada** (y los récords por especie y las mejores jornadas del mes) abren esa jornada en Jornadas y resaltan la pieza.
- **Jornada en marcha**: botón **Cancelar** junto a «Guardar captura»: borrar lo escrito, salir sin cerrar la jornada o, si no tiene capturas, descartarla (se puede deshacer).

## Icono nuevo (versión 26)

- Icono de la cesta con el pez: `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` (con margen para los móviles que recortan el icono en círculo), `apple-touch-icon.png` (iPhone), `favicon-32.png` e `icon.svg`.

## Lugares agrupados por entorno (versión 27)

- En los buscadores de Jornadas y Análisis, «Lugar donde habéis pescado» muestra solo el nombre de cada lugar, agrupado en Puertos, Mar, Embalses, Ríos y Otros (embarcación o sin entorno). Cada lugar va en el entorno con el que más se ha usado.

## Lugares: solo el nombre y el tipo de lugar aparte (versión 28)

- **Tipos de lugar**: Playa, Espigón, Rocas, Puerto, Embarcación, Río y Embalse. «Mar» se desglosa en Playa, Espigón y Rocas; las jornadas antiguas de «Mar» que no se pueden clasificar solas quedan como «Mar (sin detallar)» hasta que las cambies. Para mareas, oleaje y Pesca Galicia, Playa, Espigón y Rocas cuentan como mar.
- **Nombres sin el tipo**: «Puerto de X», «Porto de X» → «X» (Puerto); «Playa de/da/do X», «Praia X» → «X» (Playa); «Espigón de X» → «X» (Espigón); «Rocas…» de Mar → Rocas. Se aplica al cargar, al juntar datos de Drive o de otro móvil y al guardar.
- **Cambios pedidos**: Porto/Puerto de Cariño → Cariño (Puerto); Puerto de Celeiro (Viveiro) → Celeiro (Puerto); Puerto de Ribadeo → Ribadeo (Puerto); Playa de perros cerca de Area Longa → Lóngara (Playa); Playa Area Longa (San Miguel de Reinante) → Arealonga (Playa); Rocas cerca playa As Pasadas → Pasada (Playa); Portomarín sitio AC, pero debajo del puente → Portomarín sitio AC; Curso Insua de Seivane → Insua de Seivane; Francos cola del embalse → Cola (Embalse).
- Un lugar es nombre + tipo: «Cariño» puerto y «Cariño» playa son lugares distintos.
- **Drive y datos › Cambiar el nombre o el tipo de un lugar**: para corregir cualquier lugar (y los «Mar (sin detallar)»).
- La detección por GPS ya da el tipo: Puerto, Espigón, Playa, Rocas, Embalse o Río, con el nombre sin «Porto de» ni «Praia».

## Orden de Análisis (versión 29)

- Después de «Todas las capturas» van las pestañas «Agrupar y cruzar» (primera, se abre por defecto) y «Estadísticas». En «Agrupar y cruzar»: Agrupar por y Cruzar con, después «Jornadas muy buenas», «Por qué se pescó (o no)», el resumen (mayor pieza, pieza más larga, mejor jornada…) y el detalle de capturas.

## Jornadas idas y jornadas con capturas (versión 30)

- Tarjeta «🎣 Jornadas idas y jornadas con capturas» en Análisis (en «Agrupar y cruzar», después de Agrupar por, y al principio de «Estadísticas»): jornadas idas, con y sin capturas (%), piezas por jornada ida y por jornada con capturas, barra de éxito, rachas (ahora, mejor racha con capturas, racha más larga sin nada, última jornada con capturas), gráfico de los 12 últimos meses (idas frente a con capturas y su %) y tabla por años. Respeta los filtros; con filtros de captura (pez, cebo…) cuenta como «con capturas» la jornada en la que salió eso.

## Orden de «Agrupar y cruzar» (versión 31)

- Agrupar por y Cruzar con → Jornadas idas y con capturas → Resumen → Detalle de capturas → ★ Jornadas muy buenas → 📝 Por qué se pescó (o no), al final de todo.

## Mis señuelos con foto, quién pesca y Análisis en pestañas (versión 32)

- **Pestaña «Señuelos»** (nueva en la barra de abajo): alta de cada señuelo con foto (se reduce en el móvil a 360 px), nombre, tipo (minnow, vinilo, paseante, popper, jig, cucharilla, jibionera…), tamaño, peso, color, marca y notas; «Retirado» para los perdidos (conservan sus estadísticas). Cada tarjeta muestra las piezas, jornadas y % de jornadas con capturas. Los señuelos escritos a mano en capturas antiguas se pueden dar de alta con un toque y sus capturas se vinculan solas.
- **Al apuntar una captura**: fila con las fotos de tus señuelos más usados y «Mis señuelos» para elegir por foto (agrupados por tipo, con buscador y «Añadir señuelo nuevo»). La captura guarda `senueloId` y el nombre.
- **Al cerrar cada sitio**: «¿Qué señuelos usaste?» (opcional, con foto), también los que no dieron nada (`jornada.senuelos`). Así se calcula piezas por jornada en la que se usó.
- **¿Quién pesca?** al empezar la jornada (obligatorio, Jose y/o Dani; recuerda la última elección) → `jornada.pescadores`. En las jornadas antiguas se deduce «Dani y Jose» si pescaron los dos.
- **Análisis en pestañas**: Agrupar y cruzar · Resumen (cifras, lo más destacado, jornadas idas y con capturas) · Horas y luz · Fechas · Mar y luna · Tiempo · Cómo y dónde (mis señuelos con foto, tipo de señuelo, especies, tipo de pesca, quién pesca, lugares) · Destacadas y notas. La barra de pestañas se desliza y queda fija arriba.
- Nuevos datos para agrupar: «Señuelo (mis señuelos)», «Tipo de señuelo», «Quién pesca». CSV con «Quién pesca», «Señuelo de mis señuelos» y «Tipo de señuelo».

## Señuelos iguales en todos los móviles y clave para cambiar lugares (versión 33)

- Arreglado: los cambios en «Mis señuelos» no contaban como cambios sin publicar, así que los invitados seguían viendo los nombres antiguos. Ahora se publican solos como el resto.
- En el móvil de un invitado, lo del dueño (jornadas, capturas y señuelos) manda siempre sobre lo que se haya cambiado allí; los señuelos del dueño se ven pero no se pueden editar.
- «Cambiar el nombre o el tipo de un lugar» pide la clave (`admin`, en minúsculas).

## Ruta en coche, cañas, vehículos y «Mantenimientos» (versión 34)

- **Iniciar ruta** (opcional, en Pescar): eliges el vehículo y el GPS graba desde casa. «📍 He llegado al pesquero» busca el sitio (nombre y tipo de lugar; si no lo encuentra, queda en blanco). Después, como siempre: empezar a apuntar capturas, cambiar de sitio o terminar la jornada. Al terminar la jornada la ruta sigue («Volviendo a casa») hasta **«Llegar a casa · finalizar viaje»**. Se guarda en el recorrido de la salida `viaje`: vehículo, km de ida y vuelta, litros y coste (con el consumo y el precio de ese día).
- **Mantenimientos** (antes «Señuelos»): Señuelos · Cañas · Vehículos.
  - Cañas de partida: Roja 2,4 · Naranja 3,3 · Surfcasting 4,2 · Negra 2,7 · Lubinas 3,2 · Miguel · Enana. Las cañas escritas a mano se asignan solas (negra → Negra 2,7; naranja y naranja 3.6 → Naranja 3,3; roja → Roja 2,4; Surf Casting → Surfcasting 4,2; negra acantilados (3.0) → Lubinas 3,2; Miguel; enana). Las que no se reconocen («Otra») se asignan a mano en Cañas.
  - Vehículos de partida: Toyota (gasolina, 5,5 l/100 km, 1,60 €/l) y Autocaravana (diésel, 12 l/100 km, 1,70 €/l). Editables.
- **Captura**: botones con las cañas (la última usada ya marcada); se puede seguir escribiendo.
- **Quién pesca**: «Solo Jose» o «Jose y Dani».
- **Calorías de cada uno** con su peso (Datos: Jose y Dani, 62 kg por defecto). Si vais los dos, cuentan para los dos.
- **Análisis › Resumen › «Viajes y ejercicio»**: km en coche, combustible, gasto por viaje y por pieza, km caminando y kcal de Jose y de Dani, por meses. **Cómo y dónde**: tabla de cañas.
- Señuelos: «Minou» pasa a «Minnow» y «pluma hundida» a «Ninfa» en todos los datos.
- CSV: vehículo, km en coche, gasto y km a pie.

## «Maestros», precio hacia delante y «Solo Dani» (versión 35)

- La pestaña «Mantenimientos» pasa a llamarse **Maestros**.
- El consumo y el precio del combustible se toman al **iniciar la ruta**: un cambio de precio solo afecta a los viajes que se inicien después; nunca a los guardados ni al que está en curso.
- **¿Quién pesca?**: Solo Jose · Jose y Dani · Solo Dani (las calorías, para quien vaya).
- Arreglado: si el móvil cerraba la app durante la ruta en coche antes de llegar al pesquero, la ruta se perdía. Ahora sigue al volver a abrirla.

## Aviso de previsión lista (versión 36)

- En la pantalla de empezar, bajo «Antes, hacer la previsión en Pesca Galicia», se dice si ya hay una previsión de ese día en este móvil (sitio, horas y cuándo se hizo) o que aún no hay; recuerda que no hace falta «Exportar previsiones».
- Las jornadas muestran «📄 Con previsión» o «Sin previsión» (desde que existe el enlace).

## Señuelo tipo «Potera» (versión 37)

- Nuevo tipo de señuelo **Potera** (en el catálogo, en los filtros y en Análisis).
- Al abrir la app, los señuelos de tipo «Otro» que llevan «potera» en el nombre pasan solos a tipo «Potera» (se sincroniza con el resto de móviles).
- Las capturas con un señuelo escrito a mano que contiene «potera» también cuentan como «Potera» en las estadísticas.

## Fotos de cañas, km de jornadas pasadas y sitios en el Resumen (versión 38)

- **Cañas con foto** (Maestros › Cañas): se hace o se elige una foto (JPEG pequeño, se sincroniza como la de los señuelos). Sale en la lista de cañas y en los botones para elegir la caña al apuntar una captura.
- **Km de las jornadas pasadas** (una sola vez en cada móvil, marca `lqhp.km38`): a las jornadas sin ruta del GPS se les pone un viaje «estimado» de ida y vuelta en el Toyota, con el consumo y precio actuales:
  - Desde Lugo (km de ida por carretera, aproximados): Ribadeo 92, Cariño 120, Celeiro 98, Portomarín 27, Insua de Seivane 30, otros embalses (Cola, Castro del embalse…) 30.
  - Desde Santiago de Compostela: Portosín 47, Louro 68.
  - Arealonga, Pasada y Lóngara: 200 km (100 de ida y 100 de vuelta).
  - Si un mismo día hay varias jornadas, cuenta un solo viaje al sitio más lejano y las jornadas quedan unidas como una salida.
- **Editar jornada › Viaje (sin ruta del GPS)**: km de ida, desde dónde y vehículo. Vacío = sin viaje. Sirve para corregir los estimados o añadir el viaje a cualquier jornada sin ruta grabada.
- **Análisis › Resumen › Sitios a los que fuimos**: cada sitio con idas, jornadas con capturas, piezas y piezas por ida, agrupados por tipo (Puertos, Playas, Espigones, Rocas, Embalses, Ríos…). Al tocar un sitio, todo el análisis se filtra por él.

## Maestro de peces, tamaño y caña solo de la lista, km revisados (versión 39)

- **Maestros › 🐟 Peces**: lista de peces por grupo (Mar / Río y embalse) con piezas, jornadas y la mayor pieza. Se crea sola con una lista inicial y todos los peces que ya había en las capturas. Se pueden añadir, cambiar de nombre (se cambian también sus capturas) u ocultar. Se sincroniza como cañas y vehículos (`db.peces`).
- **Captura**: el pez se elige en un desplegable del maestro (con «＋ Nuevo» para añadirlo al momento); el tamaño solo Pequeño, Mediano o Grande; la caña solo de las del maestro (ya no se escribe a mano). En Revisión, lo mismo.
- **Km de las jornadas antiguas**: ya no depende de una marca de «hecho una vez». En cada arranque y tras sincronizar se ponen los km a las jornadas pasadas sin viaje que encajan con los sitios de la v38 (un viaje por día). Si en Editar jornada vacías los km, queda marcada (`sinViaje`) y no se vuelven a poner.
- **Editar jornada**: muestra siempre el viaje actual («Ahora: …»). En la segunda jornada de un mismo día dice en qué jornada está guardado el viaje; si el viaje es del GPS, lo muestra sin dejar cambiarlo.

## Tallas mínimas y fotos de los peces (versión 40)

- Maestros › Peces: cada pez tiene **foto** (hecha o elegida en el móvil), **talla mínima (cm)**, **peso mínimo (g)** y de dónde sale la talla.
- Se rellenan solas una vez (sin pisar lo que pongas a mano): lubina 36, sargo 22 y dorada 19 cm (tabla de PescadeGalicia de la guía); jurel 15, caballa 20, abadejo 30, rodaballo 30, congrio 58 y trucha 19 cm (orientativas); pulpo 1 kg y veda; black bass y carpa sin talla (especies invasoras). El resto queda vacío para completarlo.
- Al apuntar una captura, debajo del pez sale su foto y su talla; si la longitud o el peso están por debajo del mínimo, avisa en rojo para devolverlo al agua.

## Tabla oficial de tamaños mínimos (versión 41)

- Maestros › Peces lleva la tabla de tamaños mínimos de Galicia que pasó Jose: talla (o peso) y nombre científico de unos 40 peces y cefalópodos. Los que faltaban en el maestro se añaden.
- Sustituye a las tallas automáticas de la v40; no toca una talla que hayas cambiado tú a mano. Se aplica una vez por pez (`tallaV: 41`).
- Atún rojo y pez espada: vale con cumplir la talla **o** el peso (casilla nueva en el editor). Anchoa: 12 cm por prudencia (la tabla dice 10/12 cm según nota).
- Las notas (1)–(8) de la tabla no venían en la imagen: se avisa en esos peces para revisarlas.

## Fotos de la guía y sin códigos FAO (versión 42)

- Carpeta nueva **`peces/`** con 30 fotos recortadas de la guía de identificación (atún rojo, bonito, besugo, jurel, pez espada, rape, raya, calamar, choco, pulpo, abadejo, aguja, boga, breca, caballa, cabracho, chopa, congrio, dorada, faneca, gallo, julia, lenguado, lisa/muxo, maragota, merluza, mero, rodaballo, sardina y sargo). Hay que subirla a GitHub junto con `index.html`.
- Cada pez del maestro que nunca ha tenido foto toma la suya (`foto: 'peces/….jpg'`); si la cambias o la quitas, se respeta. Se añade el pez **Gallo** (sin talla en la tabla).
- Se quitan los códigos FAO de la app y de los datos.

## Sin nombre científico y textos que no se pisan (versión 43)

- Se quita el nombre científico de los peces (maestro, captura, editor y datos guardados).
- Arreglo: en las listas de Maestros (peces, cañas, señuelos, vehículos) el nombre y la talla se pisaban por un choque de estilos con la etiqueta `.mb`; ahora cada fila se ve en su sitio y los textos largos bajan de línea.

## Previsión obligatoria y cambiable el mismo día, mapa de capturas y ventanas nuevas (versión 44)

- **Empezar una jornada de hoy exige previsión** de Pesca Galicia: si hay una a menos de 5 km se enlaza sola; si solo las hay lejos, se elige una o se hace la de aquí; si no hay ninguna, se abre Pesca Galicia en tu posición (lo rellenado se conserva al volver). Sin cobertura, se puede empezar sin previsión con la clave.
- **Cambiar la previsión** («🔁 Cambiar la previsión» en la jornada): solo el mismo día de la jornada. Se elige otra de ese día o «Hacer una nueva aquí»: al volver de Pesca Galicia se enlaza sola la nueva (`st.pgRe`). Al día siguiente queda fijada.
- **Posición de cada captura**: se toma al guardarla (GPS; si no responde, un segundo intento con la posición aproximada). Si no hay manera, se avisa y queda marcada (`posErr`).
- **Análisis › 🗺️ Mapa**: cada captura en su punto, con color por pez y tamaño según piezas; filtros de pez, quién y tamaño, además de los de arriba (fechas, lugar, migas). Opción de ver en gris, en el punto de la jornada, las que no tienen posición.
- **Ventanas para preguntar** rediseñadas: icono, título centrado, botones grandes y fondo difuminado (`dlg`, `ask`, clave).

## Km del coche en jornadas con ruta del GPS y cambiar la previsión desde Jornadas (versión 45)

- Jornadas con ruta del GPS empezada ya en el pesquero (sin el viaje en coche): ahora también reciben los km estimados del coche desde casa (tabla de la v38), sin tocar los km a pie de la ruta. Se guardan en `recorrido.viaje` (marcado `estimado`).
- Editar jornada › «Viaje en coche (la ruta del GPS no lo grabó)»: km de ida, desde dónde y vehículo. Vacío = sin viaje (no se vuelve a poner).
- Jornadas › ficha de la jornada: «🔁 Cambiar la previsión» (o «📄 Enlazar una previsión») solo el mismo día; otro día pone que queda fijada.

## Mapa con todas las capturas, «quién fue» en Revisión y modo bolsillo (versión 46)

- **Análisis › Mapa**: las capturas sin posición propia (las antiguas) se ven por defecto en el punto de su jornada o, si no lo tiene, en el de otras jornadas del mismo sitio, en los lugares y pesqueros guardados en Pesca Galicia o en el pueblo (aproximado). Se distinguen con borde discontinuo. Los sitios sin ninguna posición se pueden «Situar» tocando el mapa: se guarda en sus jornadas.
- **Revisión**: una jornada sigue pendiente hasta que se marque quién fue (Solo Jose, Jose y Dani, Solo Dani), aunque se haya dado por revisada.
- **Modo bolsillo** (🌙 en la barra del recorrido): el navegador no deja grabar el GPS con la pantalla bloqueada, así que este modo deja la pantalla encendida en negro, ignora los toques y sigue grabando. Para salir, mantener pulsado 2 segundos.

## Arreglo: pantalla en blanco (versión 47)

- En la v46 un comentario dejó sin efecto parte de la función que cuenta lo que falta por revisar (`faltan`), y con datos reales la pantalla de Pescar, Jornadas y Revisión se quedaba en blanco. Corregido y probado con datos reales.

## Una jornada por día y lugar; peces según el lugar (versión 48)

- **Jornadas del mismo día y lugar** se agrupan solas en una: se queda la primera (por momento y hora), recibe todas las capturas y completa sus datos con los de las otras (tipos de pesca, quién fue, notas, horas, momentos, viaje, previsión). Las otras se borran (`mergedInto`). Antes se guarda una copia en el móvil (`lqhp.merge48`). Al empezar otra vez el mismo día en el mismo sitio, se sigue en la jornada que ya había.
- **Peces según el lugar**: al apuntar una captura solo salen los peces del tipo de lugar de la jornada: de mar (playa, espigón, rocas, puerto, embarcación, mar), de río o de embalse. Por defecto, en embalse: black bass, black bass mini, carpa y trucha; en río: trucha, bordallo/escalo, pez común de río y anguila. Se cambia en Maestros › Peces › «Dónde sale» (Mar, Río, Embalse). Al final del desplegable, «Ver también los otros peces».

## Arreglo: peces según el lugar también en la captura nueva (versión 49)

- La captura nueva no sabía de qué jornada era y mostraba todos los peces: ahora se filtran por el tipo de lugar (agua salada: mar; agua dulce: río o embalse).
- Se quita «Ver también los otros peces» y, al guardar, no se deja apuntar un pez de agua dulce en agua salada ni al revés (salvo que la captura ya lo tuviera).

## Buscar y ordenar peces (versión 50)

- Al apuntar una captura (y en Revisión), encima del desplegable de peces: **🔎 Buscar pez** (por el principio del nombre, de cualquier palabra o por iniciales: «lu» → Lubina, «bb» → Black bass) y orden **Más pescados** o **A-Z** (se recuerda). Si la búsqueda deja un solo pez, se elige solo.
- Lo mismo en Maestros › Peces.

## Elegir el pez en una ventana con buscador (versión 51)

- El pez vuelve a ser un campo tipo desplegable («Elige el pez de mar… ▾»). Al tocarlo se abre una ventana con el buscador arriba (letras o iniciales), el orden **Más pescados / A-Z** y la lista con foto, talla y piezas. Al tocar un pez se elige y se cierra. Abajo, «＋ Añadir un pez nuevo».

## Señuelos perdidos (versión 52)

- Cada señuelo tiene **Estado**: En uso, Perdido (con fecha y dónde) o Retirado. Perdidos y retirados no salen para elegir, pero conservan sus estadísticas. Se puede volver a poner «En uso» si aparece.
- Al cerrar un sitio o terminar la jornada: «¿Se perdió algún señuelo?» para marcarlo en el momento (guarda la fecha y el sitio de la jornada).
- Maestros › Señuelos: filtros **❌ Perdidos** y **Retirados**; las fichas de los perdidos dicen cuándo y dónde.
