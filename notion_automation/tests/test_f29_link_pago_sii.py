"""Enlace de pago al SII en el correo F29 (pedido del 14-nov-2026).

Cuando el F29 tiene impuesto a pagar, el correo invita al cliente a pagar su
IVA directamente en el sitio del SII. Si no hay pago (saldo a favor o sin
movimiento) el enlace no aparece: no hay nada que pagar.
"""
import email_sender as es


def _render(monto, **kw):
    return es.render("CLIENTE DEMO SPA", "Octubre 2026", monto, "Asesor", "c@gcp.cl",
                     "logo", **kw)


class TestLinkPagoSII:
    def test_url_es_del_sii(self):
        assert es.SII_PAGO_F29_URL.startswith("https://www.sii.cl/")

    def test_con_impuesto_a_pagar_incluye_link_en_html_y_txt(self):
        html, txt = _render("150000")
        assert f'href="{es.SII_PAGO_F29_URL}"' in html
        assert "pagar su IVA directamente" in html
        assert es.SII_PAGO_F29_URL in txt

    def test_saldo_a_favor_no_incluye_link(self):
        html, txt = _render("-5000")
        assert es.SII_PAGO_F29_URL not in html
        assert es.SII_PAGO_F29_URL not in txt

    def test_sin_movimiento_no_incluye_link(self):
        html, txt = _render("0")
        assert es.SII_PAGO_F29_URL not in html
        assert es.SII_PAGO_F29_URL not in txt

    def test_correo_rrhh_no_incluye_link_del_sii(self):
        html, txt = es.render("CLIENTE", "Octubre 2026", "90000", "Asesor", "c@gcp.cl", "logo",
                              template="rrhh_email", titulo_override="Imposiciones a pagar",
                              bloque_fecha_override="<p>Previred</p>", linea_fecha_override="Previred")
        assert es.SII_PAGO_F29_URL not in html
        assert es.SII_PAGO_F29_URL not in txt
