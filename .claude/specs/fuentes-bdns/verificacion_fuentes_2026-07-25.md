# Verificación de fuentes BDNS — 25 julio 2026

*Paso cero de `plan_cierre_fuentes_2026-07-25.md` §3, ejecutado en dos tandas el mismo
día. Todas las llamadas son reales, contra `https://www.infosubvenciones.es/bdnstrans/api`.
Evidencia cruda (JSON, headers, un PDF) en
`Contexto_para_mi/verificacion_bdns_2026-07-25/`. Script desechable:
`scripts/verificacion_bdns.py` — no es código de producción, no se ha tocado nada del
codebase de la app. Documento único: fusiona las dos notas parciales de la misma fecha
(eliminadas tras la fusión).*

---

## 1. Cifras confirmadas (conteos)

Todas sobre el mismo rango: año 2026 completo (`fechaDesde=01/01/2026`,
`fechaHasta=31/12/2026`, formato `dd/mm/aaaa` **confirmado como válido**).

| Consulta sobre `/convocatorias/busqueda` | `totalElements` |
|---|---:|
| Sin ningún filtro | 41.062 |
| `tiposBeneficiario=2` (solo) | 29.733 |
| `finalidad=20` (solo) | 630 |
| `finalidad=20` + `tiposBeneficiario=2` | 575 |
| `organos=56` (AECID, plural correcto) | 2.436 |
| `organo=56` / `idOrgano=56` (nombre de parámetro incorrecto) | 618.399 (= sin filtrar) |
| `regiones=20` (La Rioja, control) + `tiposBeneficiario=2` | 387 |
| `regiones=521` ("TODO EL MUNDO") + `tiposBeneficiario=2` | 334 |
| `regiones=520` ("no europeos, no NUTS") + `tiposBeneficiario=2` | 197 |
| `organos=34` (Ministerio Derechos Sociales, nodo raíz) + plazo 20/05–18/06/2026 | 0 |
| `organos=1869` (Dirección Gral. Diversidad Familiar) + año 2026 completo | 1 (la del 0,7%) |

**Coherencia verificada dos veces:**
- 575 ≤ mín(630, 29.733) — el cruce de dos filtros nunca puede superar a ninguno de
  los dos por separado, y aquí baja. ✅
- Las **21 finalidades del catálogo suman exactamente 29.733** cuando se cruzan una a
  una con `tiposBeneficiario=2` — confirma que el catálogo particiona el universo sin
  huecos ni solapes, y que el conteo del servidor es fiable. ✅

**Distribución de finalidades dentro del universo `tiposBeneficiario=2` (top 15 de 21):**

| # | Total | id | Finalidad |
|---|------:|----|---|
| 1 | 7.967 | 11 | CULTURA |
| 2 | 5.463 | 5 | SERVICIOS SOCIALES Y PROMOCIÓN SOCIAL |
| 3 | 3.703 | 4 | OTRAS PRESTACIONES ECONÓMICAS |
| 4 | 3.185 | 18 | OTRAS ACTUACIONES DE CARÁCTER ECONÓMICO |
| 5 | 2.994 | 10 | EDUCACIÓN |
| 6 | 1.295 | 14 | COMERCIO, TURISMO Y PYMES |
| 7 | 940 | 16 | INFRAESTRUCTURAS |
| 8 | 872 | 9 | SANIDAD |
| 9 | 846 | 12 | AGRICULTURA, PESCA Y ALIMENTACIÓN |
| 10 | 629 | 6 | FOMENTO DEL EMPLEO |
| **11** | **575** | **20** | **COOPERACIÓN INTERNACIONAL PARA EL DESARROLLO Y CULTURAL** |
| 12 | 568 | 17 | INVESTIGACIÓN, DESARROLLO E INNOVACIÓN |
| 13 | 195 | 8 | ACCESO A LA VIVIENDA Y FOMENTO DE LA EDIFICACIÓN |
| 14 | 160 | 13 | INDUSTRIA Y ENERGÍA |
| 15 | 135 | 3 | SEGURIDAD CIUDADANA E INSTITUCIONES PENITENCIARIAS |

Cooperación ocupa el puesto 11 de 21 — muy por detrás de Cultura y de Servicios
Sociales (donde vive, precisamente, la convocatoria del 0,7 %).

**Muestra de `anuncios[].texto` (10 convocatorias 2026, 3 Estado / 4 autonómica / 3 local):**
solo **1 de 10** trae contenido utilizable (2.264 caracteres, con beneficiarios,
objeto y plazo). Detalle en la sección 3.

---

## 2. Códigos de catálogo confirmados

| Concepto | Código | Catálogo / parámetro |
|---|---|---|
| Finalidad "cooperación internacional para el desarrollo y cultural" | **20** | `/finalidades`, param `finalidad` |
| Beneficiario "personas jurídicas que no desarrollan actividad económica" | **2** | `/beneficiarios`, param `tiposBeneficiario` |
| Ministerio de Derechos Sociales, Consumo y Agenda 2030 (nodo raíz) | **34** | `/organos?idAdmon=C`, param `organos` |
| Dirección Gral. de Diversidad Familiar y Servicios Sociales (nivel 3, cuelga de 34) | **1869** | idem |
| AECID (Agencia Estatal de Cooperación Internacional para el Desarrollo) | **56** | idem, cuelga de "Ministerio de Asuntos Exteriores..." (id 12) |
| Región "TODO EL MUNDO" | **521** | `/regiones`, param `regiones` |
| Región "no europeos, no NUTS" | **520** | idem |
| Región "ES230 - La Rioja" (usada como control) | **20** | idem — mismo número que la finalidad de cooperación, cuidado al programar: son catálogos distintos con IDs que coinciden por casualidad |
| Tipo de administración: Estado / CCAA / Local / Otras | **C / A / L / O** | `/organos`, param `idAdmon` (letras, no números) |
| Convocatoria del 0,7 % IRPF estatal 2026 | **numConv 905627** | detalle: `/convocatorias?numConv=905627` |
| Convocatoria de cooperación La Rioja 2021 (caso de referencia de la tarea) | **numConv 581364** | idem |
| Documento PDF de 581364 (resolución de la convocatoria) | **idDocumento 619846** | `/convocatorias/documentos?idDocumento=619846` |

---

## 3. Trampas de la API descubiertas

1. **`/organos` exige `idAdmon`, y solo acepta una letra (`C`/`A`/`L`/`O`).** Sin el
   parámetro, o con un valor numérico, da 400 "no tiene un formato correcto". No
   estaba documentado en ningún informe previo — el cliente de referencia no lo
   dejaba ver.

2. **Parámetros con nombre incorrecto no dan error: se ignoran en silencio y devuelven
   el total sin filtrar.** Confirmado con órgano: `organos` (plural) filtra de verdad
   (2.436 de 618.399); `organo` e `idOrgano` (singular) devuelven los 618.399
   completos sin avisar de nada. **Cualquier implementación debe validar por
   `totalElements` esperado, nunca solo por HTTP 200.**

3. **`fechaDesde`/`fechaHasta` filtran por fecha de registro en BDNS, no por plazo de
   solicitud.** Buscar la convocatoria del 0,7 % por su rango de plazo (20/05–18/06)
   dio 0 resultados porque se registró el 14/05, un día antes de que abriera el plazo.

4. **Una convocatoria no siempre cuelga del nodo raíz del organismo que uno esperaría.**
   La del 0,7 % no está bajo "Ministerio de Derechos Sociales" (id 34) sino bajo un
   órgano de nivel 3 (id 1869, Dirección General de Diversidad Familiar y Servicios
   Sociales). Buscar solo por el nodo raíz de un ministerio puede perder convocatorias
   reales de sus direcciones generales.

5. **`finalidad` NO es un filtro fiable en solitario para capturar cooperación.** La
   convocatoria del 0,7 % (108M€, la más grande en volumen de todo el tercer sector)
   tiene `descripcionFinalidad = "Servicios Sociales y Promoción Social"`, no
   cooperación. BDNS clasifica por el marco jurídico de origen del dinero, no por el
   destino real de los proyectos.

6. **`regiones` sí es un filtro real y útil**, y `regiones=521` ("TODO EL MUNDO") es
   una señal de cooperación más limpia que `finalidad=20` sola (UNICEF, ayuda
   humanitaria Venezuela, convocatoria instrumental de AECID aparecen ahí). `regiones=520`
   mezcla cooperación real con diáspora/emigración — menos limpio, mismo problema de
   "dato no auditado" que ya señalaba el informe previo sobre el sector económico.

7. **`urlBasesReguladoras` no es parte de la API de documentos, y su fiabilidad
   depende de quién convoca.** Para el Estado apunta a BOE (sólido, probado). Para
   autonómica (La Rioja) apunta a un servlet propio con token que dio 500 al probarlo
   fuera de navegador — no es un enlace directo reutilizable sin más.

8. **`/convocatorias/documentos?idDocumento=` devuelve el PDF binario tal cual**
   (`application/octet-stream`, confirmado con magic bytes `%PDF-1.5` y tamaño exacto
   al declarado), no texto extraído. Hace falta un parser de PDF aparte.

9. **`anuncios[].texto` NO es un sustituto fiable del PDF**, al contrario de lo que
   parecía con los dos primeros casos vistos. Sobre una muestra de 10 convocatorias
   2026 variadas: las de tipo "Concesión directa - instrumental" nunca tienen anuncio
   (no hay extracto competitivo que publicar, tiene sentido). Pero ni siquiera
   "Concurrencia competitiva - canónica" lo garantiza: 2 de 3 casos de ese tipo, con
   `sePublicaDiarioOficial=true`, no traían ningún anuncio en la respuesta — el diario
   oficial local no siempre está sincronizado con el módulo de anuncios de BDNS como
   sí lo está el BOE.

---

## 4. Limitaciones encontradas

- **No hay librería de PDF instalada en el proyecto** (ni `pypdf` ni `PyPDF2`). Sin
  eso, el PDF que devuelve `/convocatorias/documentos` no se puede convertir a texto.
- **El campo de URL directa de la interfaz falla contra sitios con WAF activo.**
  Probado con una URL real y vigente de una fundación privada (Fundación "la Caixa",
  convocatoria de cooperación internacional, hallada por búsqueda web, no inventada):
  falla con `403 Forbidden`, página de challenge de Cloudflare. Es una causa raíz
  distinta a la de BDNS (aquí sí hay contenido; un WAF corta la petición antes de
  llegar), aunque ambas comparten hoy la decisión #19.
- **El fallback de Firecrawl está desactivado por configuración**, aunque hay
  `FIRECRAWL_API_KEY` en `.env`: `RESEARCH_FIRECRAWL_MAX_CALLS` no está definido, así
  que `firecrawl_max_calls` vale 0 y el bucle de fallback (`graph.py:316`) nunca
  intenta Firecrawl ni una vez. Se contabiliza **por investigación** (una ejecución
  del grafo, no por sesión ni de forma global — se reinicia en cada `read_deep()`,
  sin contador persistente).
- **El coste por llamada de Firecrawl no está documentado en el proyecto.** Solo hay
  una nota cualitativa histórica (`descripcion_proyecto.md`): dos búsquedas de prueba
  gastaron el 80 % del plan gratuito escaneando 757 páginas. No hay cifra por llamada,
  y no se ha hecho ninguna llamada real a Firecrawl durante esta verificación.
- **"Región de impacto" no indica el país de destino del proyecto** (ya sabido del
  informe previo, confirmado de nuevo hoy): es el territorio de la administración que
  convoca, no el país donde se ejecuta la ayuda. El país de intervención sigue sin
  estar en ningún campo estructurado de BDNS.
- **Los catálogos de sector económico y otros campos de clasificación no son datos
  auditados** — los rellena a mano quien registra la convocatoria (recordatorio del
  informe previo, no nuevo, pero relevante para cualquier filtro que dependa de ellos).

---

## 5. Decisiones fijadas hoy

1. **La finalidad NUNCA es filtro de exclusión.** Motivo: la convocatoria del 0,7 %
   está clasificada en BDNS como "Servicios Sociales y Promoción Social", no como
   cooperación — filtrar en exclusiva por `finalidad=20` la descartaría junto con
   cualquier otra convocatoria de bandera mal etiquetada por el organismo que la
   registra. La finalidad se usa como señal que suma, nunca como criterio que quita.

2. **Filtrado en dos capas.** Capa 1 (copia local amplia): se guarda localmente todo
   lo que cumpla el filtro de beneficiario (`tiposBeneficiario=2`, personas jurídicas
   sin actividad económica) — universo generoso, sin perder nada por finalidad. Capa 2
   (selección de candidatas, estrecha): de esa copia local se seleccionan candidatas
   combinando señales — `finalidad=20` **o** `regiones=521` ("TODO EL MUNDO") — y se
   excluyen las de `tipoConvocatoria` "concesión directa" e "instrumental" (subvención
   nominativa a un beneficiario ya elegido de antemano, no hay nada que "encontrar" ni
   proceso competitivo al que una ONG pueda presentarse).

3. **Firecrawl reservado al campo de URL, nunca al rastreo automático.** El
   presupuesto de Firecrawl (`RESEARCH_FIRECRAWL_MAX_CALLS`) se reserva para cuando el
   usuario pega una URL directa de una fundación privada y el lector propio falla
   (WAF, Cloudflare, etc.) — no para profundizar automáticamente en enlaces
   descubiertos por búsqueda, donde el volumen puede ser alto y el coste no está
   acotado ni documentado.

---

*Fin del documento. Sin commits en el momento de escribirlo — ver `decisiones_pendientes.md` y `estado_proyecto.md` para el cierre formal.*
