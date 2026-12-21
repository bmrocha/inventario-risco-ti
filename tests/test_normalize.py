import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inventario_risco.models import Ativo
from inventario_risco.normalize import (
    deduplicar,
    normalizar_registro,
    parse_bool,
    parse_data,
    parse_percentual,
)


class TestParse(unittest.TestCase):
    def test_bool_portugues_e_ingles(self):
        for valor in ("sim", "SIM", "true", "1", True, 1):
            self.assertTrue(parse_bool(valor))
        for valor in ("não", "nao", "false", "0", False, 0, ""):
            self.assertFalse(parse_bool(valor))

    def test_bool_invalido(self):
        with self.assertRaises(ValueError):
            parse_bool("talvez")

    def test_datas_dois_formatos(self):
        self.assertEqual(parse_data("2026-12-21"), date(2026, 12, 21))
        self.assertEqual(parse_data("21/12/2026"), date(2026, 12, 21))
        self.assertIsNone(parse_data(""))
        self.assertIsNone(parse_data(None))

    def test_data_invalida(self):
        with self.assertRaises(ValueError):
            parse_data("ontem")

    def test_percentual_texto_e_fracao(self):
        self.assertEqual(parse_percentual("93%"), 93.0)
        self.assertEqual(parse_percentual("82,5"), 82.5)
        self.assertEqual(parse_percentual(0.54), 54.0)
        self.assertIsNone(parse_percentual(""))

    def test_percentual_fora_do_intervalo(self):
        with self.assertRaises(ValueError):
            parse_percentual(140)


class TestNormalizarRegistro(unittest.TestCase):
    def test_aliases_em_ingles_e_limpeza(self):
        ativo = normalizar_registro(
            {
                "computer_name": "  PC-TESTE-01 ",
                "os": "Windows 11 Pro",
                "local_admin": "yes",
                "disk_usage_percent": "55%",
                "owner": " Pessoa   Fictícia ",
            }
        )
        self.assertEqual(ativo.hostname, "PC-TESTE-01")
        self.assertTrue(ativo.usuario_admin_local)
        self.assertEqual(ativo.disco_uso_percentual, 55.0)
        self.assertEqual(ativo.responsavel, "Pessoa Fictícia")

    def test_hostname_obrigatorio(self):
        with self.assertRaises(ValueError):
            normalizar_registro({"sistema_operacional": "Windows 11"})

    def test_deduplicar_mantem_coleta_mais_recente(self):
        antigo = Ativo(hostname="PC-01", numero_serie="S1", coletado_em=date(2026, 11, 1), setor="Antigo")
        novo = Ativo(hostname="PC-01", numero_serie="S1", coletado_em=date(2026, 12, 1), setor="Novo")
        outro = Ativo(hostname="PC-02", numero_serie="S2")
        unicos, removidos = deduplicar([antigo, novo, outro])
        self.assertEqual(removidos, 1)
        self.assertEqual(len(unicos), 2)
        self.assertEqual(unicos[0].setor, "Novo")


if __name__ == "__main__":
    unittest.main()
