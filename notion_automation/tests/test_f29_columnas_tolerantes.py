"""Lectura tolerante de columnas del F29 (mayúsculas / espacios al borde).

Caso real (13-oct-2026): en 'Contable septiembre' la columna se llama
'Honorarios pendientes' (p minúscula) y el código buscaba 'Honorarios
Pendientes'. Notion distingue mayúsculas, así que el monto llegaba vacío y el
correo F29 salía SIN el bloque de honorarios, sin ningún error visible.
"""
from unittest.mock import patch
import app as A
import notion_client as nc
import email_sender as es

PID = "12345678-1234-1234-1234-123456789012"


def _page(honorarios_col: str, honorarios=85000):
    return {
        "id": PID,
        "parent": {"database_id": "db", "data_source_id": nc.DS_CONTABLE_JUNIO},
        "last_edited_time": "2026-10-13T12:00:00.000Z",
        "properties": {
            A.P_NOMBRE: {"type": "title", "title": [{"plain_text": "CLIENTE DEMO SPA"}]},
            A.P_EMAIL:  {"type": "email", "email": "cliente@example.com"},
            A.P_MONTO:  {"type": "number", "number": 12345},
            honorarios_col: {"type": "number", "number": honorarios},
            A.P_ADVISER: {"type": "people", "people": [{"name": "Sebastián Robles"}]},
        },
    }


def _enviar_con(page) -> dict:
    with patch.object(nc, "get_page", return_value=page), \
         patch.object(nc, "derivar_month_desde_base", return_value="Septiembre 2026"), \
         patch.object(es, "enviar", return_value="asesor@gcp.com") as m_enviar, \
         patch.object(nc, "update_props"), \
         patch.object(A.alertas, "avisar_fallo_asesor"):
        r = A._procesar_page(PID)
    assert r["ok"] is True
    return m_enviar.call_args.kwargs


class TestHonorariosTolerante:
    def test_columna_con_p_minuscula_se_lee(self):
        kw = _enviar_con(_page("Honorarios pendientes"))
        assert kw["honorarios"] == "85000"

    def test_columna_con_espacio_al_final_se_lee(self):
        kw = _enviar_con(_page("Honorarios Pendientes "))
        assert kw["honorarios"] == "85000"

    def test_nombre_exacto_sigue_funcionando(self):
        kw = _enviar_con(_page("Honorarios Pendientes"))
        assert kw["honorarios"] == "85000"


class TestPropTolerante:
    def test_prefiere_el_nombre_exacto(self):
        props = {"Impuestos": {"v": 1}, "impuestos": {"v": 2}}
        assert A._prop(props, "Impuestos") == {"v": 1}

    def test_columna_ausente_devuelve_dict_vacio(self):
        assert A._prop({}, "Honorarios Pendientes") == {}
