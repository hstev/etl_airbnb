# Análisis inicial de los datos disponibles

## 1. Revisión de la base generada por el ETL

La base de datos resultante del proceso ETL se encuentra en `data/airbnb.db` y contiene una tabla final llamada `airbnb`.

Esta tabla consolida información proveniente de:
- `calendar` (disponibilidad y precio por fecha),
- `listings` (características del alojamiento y ubicación),
- `reviews` (actividad histórica de reseñas, agregada por alojamiento).

Columnas disponibles en la tabla `airbnb`:

- `listing_id`
- `date`
- `year`
- `month`
- `day`
- `quarter`
- `available`
- `minimum_nights`
- `price`
- `price_category`
- `neighbourhood`
- `room_type`
- `number_of_reviews`
- `reviews_count`
- `reviewers_unique`

## 2. Tablas y variables seleccionadas para el objetivo de análisis

Objetivo: estudiar el mercado de alojamientos en términos de precio, disponibilidad, localización, tipología de alojamiento y señales de demanda.

### Tabla seleccionada

- `airbnb` (tabla final integrada):
	contiene en una sola estructura los campos necesarios para analizar oferta, precio, estacionalidad y demanda sin depender de uniones adicionales.

### Variables seleccionadas

- Identificación:
	- `listing_id`

- Tiempo y estacionalidad:
	- `date`, `year`, `month`, `quarter`

- Oferta y reglas del alojamiento:
	- `available`, `minimum_nights`

- Precio:
	- `price`, `price_category`

- Segmentación espacial y de producto:
	- `neighbourhood`, `room_type`

- Señales de demanda/actividad:
	- `number_of_reviews`, `reviews_count`, `reviewers_unique`

## 3. Justificación de pertinencia para estudiar el mercado de alojamientos

- `price` y `price_category`:
	permiten estimar el nivel de precios del mercado y comparar segmentos (económico, estándar, premium, lujo).

- `available`:
	aproxima presión de demanda/oferta en cada fecha. Menor disponibilidad suele asociarse con mayor ocupación efectiva del mercado.

- `date`, `month`, `quarter`:
	hacen posible detectar estacionalidad (picos y valles) y cambios temporales en precio y disponibilidad.

- `neighbourhood`:
	permite identificar zonas con mayor precio, mayor actividad y diferencias territoriales de la oferta.

- `room_type`:
	segmenta el mercado por tipo de producto (alojamiento completo, habitación privada, etc.), variable clave para comparar precios y disponibilidad de forma justa.

- `minimum_nights`:
	aporta contexto regulatorio/comercial de cada anuncio; condiciona accesibilidad de la oferta para estancias cortas y afecta la dinámica de reserva.

- `number_of_reviews`, `reviews_count`, `reviewers_unique`:
	funcionan como indicadores indirectos de tracción del anuncio (actividad histórica y volumen relativo de interacción de huéspedes).

- `listing_id`:
	permite análisis longitudinal por propiedad (evolución de precio/disponibilidad en el tiempo).

## 4. Variables no prioritarias en esta fase

- `day`:
	se puede conservar para análisis fino, pero no es indispensable para el diagnóstico inicial; `month` y `quarter` suelen ser suficientes al inicio.

## 5. Conclusión del análisis inicial

Para el objetivo propuesto, la tabla `airbnb` es pertinente y suficiente como base analítica inicial. Integra variables de precio, disponibilidad, ubicación, tipo de alojamiento y señales de demanda, que son los ejes centrales para estudiar el comportamiento del mercado de alojamientos y construir métricas descriptivas comparables entre zonas, segmentos y periodos.


###########################

## 6. Clasificación de las variables seleccionadas

Base de referencia: `data/airbnb.csv` con 9,873,624 registros.

| Variable | Tipo de variable | Observaciones relevantes sobre el dato |
|---|---|---|
| `listing_id` | Identificador (numérica discreta) | ID único del alojamiento. Sin nulos (0.00%). 27,051 valores únicos. |
| `date` | Fecha | Variable temporal para series y estacionalidad. Sin nulos y sin valores no parseables (0.00%). |
| `year` | Numérica discreta | Derivada de `date`. Sin nulos. Rango observado: 2025 a 2026. |
| `month` | Numérica discreta | Derivada de `date`. Sin nulos. Rango 1 a 12, sin valores fuera de rango. |
| `day` | Numérica discreta | Derivada de `date`. Sin nulos. Rango 1 a 31. |
| `quarter` | Numérica discreta (ordinal) | Derivada de `date`. Sin nulos. Rango 1 a 4, sin valores fuera de rango. |
| `available` | Categórica binaria | Estado de disponibilidad por fecha. Sin nulos. 2 categorías y sin valores atípicos fuera de {t, f, true, false, 0, 1}. |
| `minimum_nights` | Numérica discreta | Regla comercial del anuncio. Sin nulos. Rango 1 a 1125; el máximo sugiere posibles outliers o políticas extremas. |
| `price` | Numérica continua | Precio por fecha. 12.88% de nulos. Rango 61.0 a 900000.0; sin valores negativos, pero máximos muy altos que requieren revisión de outliers. Unidad monetaria: validar contra la fuente. |
| `price_category` | Categórica ordinal | Segmento de precio (económico, estándar, premium, lujo). 12.88% de nulos, alineado con nulos de `price`. Sin inconsistencias con la regla de categorización (`mismatch=0`). |
| `neighbourhood` | Categórica nominal | Ubicación del alojamiento para segmentación espacial. Sin nulos. 16 categorías. |
| `room_type` | Categórica nominal | Tipo de producto ofertado (p. ej., alojamiento completo, habitación privada). Sin nulos. 4 categorías. |
| `number_of_reviews` | Numérica discreta | Conteo histórico de reseñas del anuncio. Sin nulos. Rango 0 a 1434. |
| `reviews_count` | Numérica discreta | Conteo agregado de reseñas por `listing_id` en la tabla de reviews. 12.57% de nulos (alojamientos sin match en agregación). Rango 1 a 1434 en no nulos. |
| `reviewers_unique` | Numérica discreta | Número de reviewers únicos por `listing_id`. 12.57% de nulos. Rango 1 a 1384 en no nulos. |

Nota de calidad del dato:
- Los nulos en `price` y `price_category` son relevantes para cualquier análisis de precios.
- Los nulos en `reviews_count` y `reviewers_unique` pueden interpretarse como ausencia de actividad de reseñas o falta de correspondencia en la agregación, por lo que conviene definir una regla analítica (imputar 0 o tratar como faltante) antes del modelado.

###################

## 7. Formulación de preguntas de negocio

Este apartado retoma y refina preguntas de análisis orientadas al mercado de alojamientos (adaptadas al contexto de Ciudad de México), verificando que todas puedan responderse con la tabla final `airbnb` y representarse en un dashboard.

| Pregunta de análisis refinada y validada | Justificación breve (importancia) | Variables de la base ETL que la responden | Visualización sugerida en dashboard |
|---|---|---|---|
| 1. ¿Cómo varía el precio promedio por mes y trimestre en la ciudad? | Permite identificar estacionalidad de precios y periodos de mayor/menor presión del mercado. | `price`, `date`, `month`, `quarter`, `year` | Línea temporal (precio promedio por mes) + barras por trimestre |
| 2. ¿Qué zonas (`neighbourhood`) presentan precios más altos y más bajos? | Ayuda a comparar competitividad territorial y segmentar el mercado por ubicación. | `neighbourhood`, `price`, `price_category` | Barras horizontales ordenadas por precio mediano/promedio + boxplot por zona |
| 3. ¿Qué diferencias de precio existen entre tipos de alojamiento (`room_type`)? | Permite entender el posicionamiento comercial por tipo de producto (mercado comparativo justo). | `room_type`, `price`, `price_category` | Boxplot por `room_type` + barras de precio promedio |
| 4. ¿Cómo se relaciona la disponibilidad con el precio por segmento y por zona? | Describe patrones de oferta/demanda: menor disponibilidad puede asociarse con mayor presión del mercado. | `available`, `price`, `price_category`, `neighbourhood`, `room_type` | Heatmap (zona vs categoría de precio) con tasa de disponibilidad + dispersión precio-disponibilidad |
| 5. ¿Qué proporción del mercado se concentra en cada categoría de precio? | Permite dimensionar la estructura del mercado (económico, estándar, premium, lujo). | `price_category`, `price` | Barras apiladas / dona de participación por categoría |
| 6. ¿Cómo se distribuyen las reglas de estancia mínima (`minimum_nights`) por zona y tipo de alojamiento? | Ayuda a detectar barreras de acceso para estancias cortas y diferencias comerciales por segmento. | `minimum_nights`, `neighbourhood`, `room_type` | Boxplot de `minimum_nights` por zona/tipo + histograma |
| 7. ¿Qué zonas y tipos de alojamiento muestran mayor actividad de reseñas? | Las reseñas son una señal indirecta de tracción y dinámica de la demanda. | `number_of_reviews`, `reviews_count`, `reviewers_unique`, `neighbourhood`, `room_type` | Barras por zona/tipo + ranking Top N |
| 8. ¿Cómo evoluciona la disponibilidad mensual por tipo de alojamiento? | Permite identificar comportamiento estacional de la oferta efectiva en cada segmento. | `available`, `month`, `year`, `room_type`, `date` | Línea múltiple (tasa de disponibilidad mensual por `room_type`) |

### Validación de factibilidad analítica

- Todas las preguntas son descriptivas/comparativas y no requieren modelado avanzado.
- Todas pueden responderse usando únicamente la tabla `airbnb` (sin fuentes externas).
- Todas son representables en dashboard con visualizaciones estándar (líneas, barras, boxplots, heatmaps y rankings).

### Criterios de ajuste aplicados a las preguntas

- Claridad: cada pregunta define explícitamente dimensión de análisis (tiempo, zona, tipo o precio).
- Pertinencia: cada pregunta aporta al entendimiento del mercado (precio, oferta, segmentación y señales de demanda).
- Trazabilidad con datos: cada pregunta mapea a variables concretas existentes en la base.

#########################

## 8. Definición de métricas e indicadores

Las siguientes métricas permiten responder de forma directa cada pregunta de negocio con estadística descriptiva básica (conteos, promedios, mínimos, máximos y distribuciones).

| Pregunta de negocio a la que responde | Métrica o indicador definido | Explicación de su significado o utilidad |
|---|---|---|
| ¿Cómo varía el precio promedio por mes y trimestre en la ciudad? | 1) Precio promedio mensual: `AVG(price)` por `year` y `month` 2) Precio promedio trimestral: `AVG(price)` por `year` y `quarter` 3) Rango mensual de precio: `MIN(price)` y `MAX(price)` | Permite describir la estacionalidad del precio, comparar periodos y detectar meses/trimestres con mayor dispersión. |
| ¿Qué zonas (`neighbourhood`) presentan precios más altos y más bajos? | 1) Precio promedio por zona: `AVG(price)` por `neighbourhood` 2) Precio mediano por zona: `MEDIAN(price)` por `neighbourhood` 3) Extremos por zona: `MIN(price)` y `MAX(price)` | Ayuda a construir ranking de zonas caras/baratas y a evitar sesgos por outliers usando mediana además del promedio. |
| ¿Qué diferencias de precio existen entre tipos de alojamiento (`room_type`)? | 1) Precio promedio por tipo: `AVG(price)` por `room_type` 2) Precio mediano por tipo: `MEDIAN(price)` 3) Distribución por tipo: percentiles (P25, P75) o rango intercuartílico | Permite comparar segmentos de producto y entender brechas de precio entre tipos de alojamiento. |
| ¿Cómo se relaciona la disponibilidad con el precio por segmento y por zona? | 1) Tasa de disponibilidad: `% available = COUNT(available='t') / COUNT(*)` 2) Precio promedio en disponibles vs no disponibles 3) Tasa de disponibilidad por zona y categoría de precio | Describe patrones de oferta efectiva y su relación con el nivel de precio en cada segmento y territorio. |
| ¿Qué proporción del mercado se concentra en cada categoría de precio? | 1) Participación por categoría: `COUNT(*)` por `price_category` / total 2) Número de anuncios únicos por categoría: `COUNT(DISTINCT listing_id)` 3) Precio promedio por categoría | Permite dimensionar la estructura del mercado y ver qué tan concentrado está en cada nivel de precio. |
| ¿Cómo se distribuyen las reglas de estancia mínima (`minimum_nights`) por zona y tipo de alojamiento? | 1) Promedio de estancia mínima: `AVG(minimum_nights)` por zona/tipo 2) Mínimo y máximo: `MIN` y `MAX` 3) Distribución: frecuencia por tramos (1-2, 3-7, 8-30, >30 noches) | Ayuda a identificar barreras para estancias cortas y diferencias de política comercial por segmento. |
| ¿Qué zonas y tipos de alojamiento muestran mayor actividad de reseñas? | 1) Reseñas promedio por anuncio: `AVG(number_of_reviews)` 2) Reseñas agregadas por zona/tipo: `SUM(reviews_count)` 3) Reviewers únicos promedio: `AVG(reviewers_unique)` | Funciona como señal de tracción del mercado y permite comparar actividad relativa entre zonas y tipos de alojamiento. |
| ¿Cómo evoluciona la disponibilidad mensual por tipo de alojamiento? | 1) Tasa de disponibilidad mensual por tipo: `% available` por `year`, `month`, `room_type` 2) Conteo de registros disponibles/no disponibles por mes y tipo 3) Variación mensual de la tasa (diferencia frente al mes previo) | Permite identificar estacionalidad de oferta efectiva por segmento y cambios mensuales en comportamiento de disponibilidad. |

Notas metodológicas para el uso de métricas:
- Para métricas de precio, excluir registros con `price` nulo para evitar sesgo en promedios y rangos.
- Para métricas de reseñas (`reviews_count`, `reviewers_unique`), definir previamente si los nulos se tratan como 0 o como faltantes.
- Para comparabilidad entre zonas, complementar promedios con conteos (`COUNT(*)` o `COUNT(DISTINCT listing_id)`) y evitar conclusiones con muestras pequeñas.

#########################

## 9. Selección justificada de visualizaciones

Este apartado documenta la elección de gráficos para el dashboard, asegurando coherencia con las preguntas de negocio y aplicando criterios de claridad, legibilidad y utilidad analítica.

| Pregunta de negocio | Descripción de la visualización propuesta | Variables que se grafican | Justificación de la selección del gráfico | Por qué facilita la interpretación |
|---|---|---|---|---|
| ¿Cómo varía el precio promedio por mes y trimestre en la ciudad? | Gráfico de líneas para evolución mensual + barras para comparación por trimestre. | Eje X: `month`/`quarter`; Eje Y: `AVG(price)`; color por `year`. | La línea es el estándar para series temporales y las barras comparan magnitudes discretas por trimestre de forma directa. | Permite detectar tendencia, estacionalidad y cambios entre periodos sin ambigüedad visual. |
| ¿Qué zonas (`neighbourhood`) presentan precios más altos y más bajos? | Barras horizontales ordenadas por precio mediano + boxplot complementario por zona. | Categoría: `neighbourhood`; valor: `MEDIAN(price)` y distribución de `price`. | Las barras ordenadas facilitan ranking; el boxplot agrega contexto de dispersión y outliers por zona. | Se entiende rápidamente qué zonas lideran en precio y qué tan estable o dispersa es cada zona. |
| ¿Qué diferencias de precio existen entre tipos de alojamiento (`room_type`)? | Boxplot por tipo de alojamiento + barra de promedio por tipo. | Categoría: `room_type`; valor: `price`. | El boxplot es adecuado para comparar distribuciones entre grupos; la barra resume nivel promedio. | Muestra al mismo tiempo centro, variabilidad y valores extremos por tipo de alojamiento. |
| ¿Cómo se relaciona la disponibilidad con el precio por segmento y por zona? | Heatmap de tasa de disponibilidad por zona y categoría de precio + dispersión precio-disponibilidad. | Ejes heatmap: `neighbourhood` y `price_category`; color: `% available`. Dispersión: `price` vs `available` agregada. | El heatmap resume dos dimensiones categóricas; la dispersión permite explorar relación entre variables numéricas/binarias en forma agregada. | Permite localizar patrones de alta/baja disponibilidad por segmento y comparar su comportamiento de precio. |
| ¿Qué proporción del mercado se concentra en cada categoría de precio? | Barras de participación por categoría de precio (preferido) y dona opcional para resumen ejecutivo. | Categoría: `price_category`; valor: `COUNT(*)` o `% participación`. | Las barras comparan proporciones con más precisión que una dona; la dona solo como apoyo visual. | Hace evidente la concentración del mercado y facilita comparar diferencias pequeñas entre categorías. |
| ¿Cómo se distribuyen las reglas de estancia mínima (`minimum_nights`) por zona y tipo de alojamiento? | Histograma por tramos de noches + boxplot por zona o tipo. | `minimum_nights` (numérica), agrupado por `neighbourhood` o `room_type`. | El histograma muestra forma de la distribución; el boxplot permite comparar grupos y detectar extremos. | Facilita identificar políticas restrictivas y heterogeneidad entre segmentos del mercado. |
| ¿Qué zonas y tipos de alojamiento muestran mayor actividad de reseñas? | Barras agrupadas (zona/tipo) + ranking Top N de mayor actividad. | Categorías: `neighbourhood`, `room_type`; valores: `SUM(reviews_count)`, `AVG(number_of_reviews)`. | Las barras son ideales para comparar volúmenes entre categorías; Top N evita saturación en dashboards. | Permite detectar rápidamente dónde se concentra la interacción de huéspedes y priorizar segmentos. |
| ¿Cómo evoluciona la disponibilidad mensual por tipo de alojamiento? | Línea múltiple por tipo de alojamiento con tasa mensual de disponibilidad. | Eje X: `month` (y `year`); Eje Y: `% available`; serie: `room_type`. | La línea múltiple permite comparar evoluciones temporales simultáneas por segmento de forma compacta. | Hace visible qué tipos muestran mayor estabilidad o estacionalidad en disponibilidad. |

### Criterios básicos aplicados de buena visualización

- Se priorizan gráficos acordes al tipo de variable: líneas para tiempo, barras para comparación categórica, boxplots para distribución y heatmaps para cruces categóricos.
- Se evita la sobrecarga visual: máximo 1 mensaje principal por gráfico y uso de Top N cuando hay muchas categorías.
- Se controla el uso de color: paleta consistente y con significado (por ejemplo, intensidad para disponibilidad, no colores decorativos).
- Se ordenan categorías (de mayor a menor) para mejorar lectura y comparación.
- Se recomienda etiquetar unidades, periodos y filtros activos para evitar interpretaciones ambiguas.

### Coherencia con las preguntas del análisis

- Cada visualización propuesta responde de forma directa a una pregunta de negocio refinada.
- Ninguna visualización requiere variables externas a la tabla `airbnb`.
- El conjunto propuesto permite cubrir descripción, comparación e identificación de comportamientos del mercado de alojamientos en Ciudad de México.
