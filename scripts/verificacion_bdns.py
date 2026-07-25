"""Script de verificación puntual de la API de BDNS, ejecutado el 25-07-2026.
El futuro script de refresco de la spec `fuentes-bdns` partirá de este.

No es código de producción. Confirma contra el servidor real los endpoints y
parámetros que el informe `informe_campos_fuentes_BDNS_2026-07-25.md` dedujo del
cliente `bdns-fetch`. Guarda toda respuesta cruda en
`Contexto_para_mi/verificacion_bdns_2026-07-25/`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

BASE = "https://www.infosubvenciones.es/bdnstrans/api"
OUT = Path(__file__).resolve().parent.parent / "Contexto_para_mi" / "verificacion_bdns_2026-07-25"
OUT.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "application/json",
}

client = httpx.Client(timeout=30, follow_redirects=True, headers=HEADERS)


def call(label: str, path: str, params: dict) -> dict | list | None:
    url = f"{BASE}{path}"
    print(f"\n=== {label} ===")
    print(f"GET {url} params={params}")
    try:
        resp = client.get(url, params=params)
        status = resp.status_code
        print(f"status={status}")
        (OUT / f"{label}.headers.txt").write_text(
            f"status={status}\nurl={resp.url}\n\n" + "\n".join(f"{k}: {v}" for k, v in resp.headers.items()),
            encoding="utf-8",
        )
        raw = resp.text
        (OUT / f"{label}.raw.txt").write_text(raw, encoding="utf-8")
        try:
            data = resp.json()
            (OUT / f"{label}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            return data
        except Exception as exc:  # noqa: BLE001
            print(f"NO ES JSON válido: {exc}")
            return None
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR de red/HTTP: {exc}")
        (OUT / f"{label}.error.txt").write_text(str(exc), encoding="utf-8")
        return None


def section_1_catalogos() -> None:
    endpoints = [
        "finalidades",
        "beneficiarios",
        "regiones",
        "instrumentos",
        "sectores",
        "actividades",
        "objetivos",
        "reglamentos",
        "organos",
    ]
    for ep in endpoints:
        call(f"catalogo_{ep}", f"/{ep}", {"vpd": "GE"})
    # /organos exige idAdmon (código de tipo de administración; probado empíricamente:
    # "C" = Estado funciona, valores numéricos y vacío dan 400). Se prueban las letras
    # candidatas para ver el catálogo completo y confirmar el significado de cada una.
    for idAdmon in ["C", "A", "L", "O"]:
        call(f"catalogo_organos_{idAdmon}", "/organos", {"vpd": "GE", "idAdmon": idAdmon})


# Códigos confirmados en vivo (sección 1, 25-07-2026):
FINALIDAD_COOPERACION = 20  # "COOPERACIÓN INTERNACIONAL PARA EL DESARROLLO Y CULTURAL"
BENEFICIARIO_PERSONA_JURIDICA_SIN_ACTIVIDAD = 2  # "PERSONAS JURÍDICAS QUE NO DESARROLLAN ACTIVIDAD ECONÓMICA"
ORGANO_MINISTERIO_DERECHOS_SOCIALES = 34  # idAdmon=C


def section_2_busqueda_filtrada() -> None:
    base_params = {
        "vpd": "GE",
        "fechaDesde": "01/01/2026",
        "fechaHasta": "31/12/2026",
        "pageSize": 25,
        "page": 0,
        "order": "fechaRecepcion",
        "direccion": "desc",
    }
    call("busqueda_2026_sin_filtro", "/convocatorias/busqueda", base_params)

    filtrado_params = dict(base_params)
    filtrado_params["finalidad"] = FINALIDAD_COOPERACION
    filtrado_params["tiposBeneficiario"] = BENEFICIARIO_PERSONA_JURIDICA_SIN_ACTIVIDAD
    call("busqueda_2026_con_finalidad_y_beneficiario", "/convocatorias/busqueda", filtrado_params)

    # Solo finalidad, para aislar si el problema (si lo hay) es el nombre del
    # parámetro de finalidad o el de tiposBeneficiario.
    solo_finalidad = dict(base_params)
    solo_finalidad["finalidad"] = FINALIDAD_COOPERACION
    call("busqueda_2026_solo_finalidad", "/convocatorias/busqueda", solo_finalidad)


def section_3_convocatoria_07() -> None:
    params_organo = {
        "vpd": "GE",
        "fechaDesde": "20/05/2026",
        "fechaHasta": "18/06/2026",
        "pageSize": 50,
        "page": 0,
        "organos": ORGANO_MINISTERIO_DERECHOS_SOCIALES,
    }
    call("busqueda_07_por_organo_y_fechas", "/convocatorias/busqueda", params_organo)

    params_texto = {
        "vpd": "GE",
        "fechaDesde": "20/05/2026",
        "fechaHasta": "18/06/2026",
        "pageSize": 50,
        "page": 0,
        "descripcion": "0,7%",
        "descripcionTipoBusqueda": 2,
    }
    call("busqueda_07_por_descripcion", "/convocatorias/busqueda", params_texto)

    params_sin_texto = {
        "vpd": "GE",
        "fechaDesde": "20/05/2026",
        "fechaHasta": "18/06/2026",
        "pageSize": 50,
        "page": 0,
    }
    call("busqueda_07_por_fechas_sin_texto", "/convocatorias/busqueda", params_sin_texto)


def section_4_detalle_documentos() -> None:
    call("detalle_581364", "/convocatorias", {"numConv": "581364", "vpd": "GE"})


def section_5_solo_beneficiario() -> None:
    base_params = {
        "vpd": "GE",
        "fechaDesde": "01/01/2026",
        "fechaHasta": "31/12/2026",
        "pageSize": 25,
        "page": 0,
    }
    params = dict(base_params)
    params["tiposBeneficiario"] = BENEFICIARIO_PERSONA_JURIDICA_SIN_ACTIVIDAD
    call("busqueda_2026_solo_beneficiario", "/convocatorias/busqueda", params)


def section_6_distribucion_finalidades() -> None:
    finalidades = json.loads((OUT / "catalogo_finalidades.json").read_text(encoding="utf-8"))
    base_params = {
        "vpd": "GE",
        "fechaDesde": "01/01/2026",
        "fechaHasta": "31/12/2026",
        "pageSize": 1,
        "page": 0,
        "tiposBeneficiario": BENEFICIARIO_PERSONA_JURIDICA_SIN_ACTIVIDAD,
    }
    resultados = []
    for f in finalidades:
        params = dict(base_params)
        params["finalidad"] = f["id"]
        data = call(f"finalidad_{f['id']}_beneficiario2", "/convocatorias/busqueda", params)
        total = data.get("totalElements") if isinstance(data, dict) else None
        resultados.append({"id": f["id"], "descripcion": f["descripcion"], "total": total})
    (OUT / "distribucion_finalidades_beneficiario2.json").write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def section_7_regiones_no_espana() -> None:
    base_params = {
        "vpd": "GE",
        "fechaDesde": "01/01/2026",
        "fechaHasta": "31/12/2026",
        "pageSize": 25,
        "page": 0,
        "tiposBeneficiario": BENEFICIARIO_PERSONA_JURIDICA_SIN_ACTIVIDAD,
    }
    for region_id, label in [(521, "todo_el_mundo"), (520, "no_europeos")]:
        params = dict(base_params)
        params["regiones"] = region_id
        call(f"busqueda_2026_beneficiario2_region_{label}", "/convocatorias/busqueda", params)
    # Control: mismo filtro con un id de región española conocida (La Rioja=20) para
    # confirmar que el parámetro "regiones" filtra de verdad y no se ignora en silencio.
    control = dict(base_params)
    control["regiones"] = 20
    call("busqueda_2026_beneficiario2_region_control_larioja", "/convocatorias/busqueda", control)


def section_8_muestra_anuncios(numconvs: list[str]) -> None:
    for num in numconvs:
        call(f"detalle_{num}", "/convocatorias", {"numConv": num, "vpd": "GE"})


if __name__ == "__main__":
    section = sys.argv[1] if len(sys.argv) > 1 else "all"
    if section in ("all", "1"):
        section_1_catalogos()
    if section in ("all", "2"):
        section_2_busqueda_filtrada()
    if section in ("all", "3"):
        section_3_convocatoria_07()
    if section in ("all", "4"):
        section_4_detalle_documentos()
    print("\nHecho. Evidencias en:", OUT)
