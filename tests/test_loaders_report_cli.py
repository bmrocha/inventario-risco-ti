import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inventario_risco.cli import main
from inventario_risco.loaders import importar_arquivo, importar_csv, importar_json
from inventario_risco.models import Ativo, Relatorio
from inventario_risco.report import gerar_html, gerar_json, gerar_markdown
from inventario_risco.rules import avaliar_inventario

RAIZ = Path(__file__).resolve().parents[1]
REF = date(2026, 12, 21)

CSV_TESTE = """# DADOS FICTICIOS DE TESTE
hostname;sistema_operacional;antivirus_status;backup_status;usuario_admin_local;disco_uso_percentual;responsavel
PC-FICTICIO-01;Windows 11 Pro;ativo;ok;nao;40;Pessoa Fictícia
;Windows 11 Pro;ativo;ok;nao;40;Sem hostname
"""


class TestImportacao(unittest.TestCase):
    def test_csv_ponto_e_virgula_e_linha_invalida(self):
        resultado = importar_csv(CSV_TESTE)
        self.assertEqual(len(resultado.ativos), 1)
        self.assertEqual(len(resultado.erros), 1)
        self.assertTrue(resultado.dados_ficticios)

    def test_json_com_envelope_ficticio(self):
        texto = json.dumps(
            {
                "dados_ficticios": True,
                "ativos": [{"hostname": "PC-FICTICIO-02", "responsavel": "Pessoa Fictícia"}],
            }
        )
        resultado = importar_json(texto)
        self.assertEqual(len(resultado.ativos), 1)
        self.assertTrue(resultado.dados_ficticios)

    def test_json_invalido(self):
        with self.assertRaises(ValueError):
            importar_json("{invalido")

    def test_base_ficticia_do_projeto(self):
        resultado = importar_arquivo(RAIZ / "data" / "inventario-ficticio.csv")
        self.assertTrue(resultado.dados_ficticios)
        self.assertEqual(len(resultado.ativos), 12)
        self.assertEqual(resultado.duplicados_removidos, 1)
        self.assertEqual(len(resultado.erros), 1)

    def test_formato_nao_suportado(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "inventario.txt"
            caminho.write_text("x", encoding="utf-8")
            with self.assertRaises(ValueError):
                importar_arquivo(caminho)


class TestRelatorio(unittest.TestCase):
    def _relatorio(self, hostname="PC-FICTICIO-01"):
        ativo = Ativo(
            hostname=hostname,
            sistema_operacional="Windows 7",
            antivirus_status="desativado",
            backup_status="ausente",
            usuario_admin_local=True,
            disco_uso_percentual=95,
            setor="Setor Fictício",
        )
        return Relatorio(
            data_referencia=REF,
            resultados=avaliar_inventario([ativo], REF),
            dados_ficticios=True,
        )

    def test_markdown_tem_resumo_e_aviso_ficticio(self):
        texto = gerar_markdown(self._relatorio())
        self.assertIn("Base fictícia de demonstração", texto)
        self.assertIn("PC-FICTICIO-01", texto)
        self.assertIn("Como ler o score", texto)

    def test_html_escapa_conteudo_do_inventario(self):
        texto = gerar_html(self._relatorio(hostname="<script>alert(1)</script>"))
        self.assertNotIn("<script>alert(1)</script>", texto)
        self.assertIn("&lt;script&gt;", texto)

    def test_json_estruturado(self):
        dados = json.loads(gerar_json(self._relatorio()))
        self.assertTrue(dados["dados_ficticios"])
        self.assertEqual(dados["total_ativos"], 1)
        self.assertGreater(dados["ativos"][0]["score"], 0)


class TestCli(unittest.TestCase):
    def test_regras(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            codigo = main(["regras"])
        self.assertEqual(codigo, 0)
        self.assertIn("SO_FORA_SUPORTE", saida.getvalue())

    def test_analisar_gera_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "relatorio.md"
            saida = io.StringIO()
            with redirect_stdout(saida):
                codigo = main(
                    [
                        "analisar",
                        str(RAIZ / "data" / "inventario-ficticio.csv"),
                        "--data-referencia",
                        "2026-12-21",
                        "--saida",
                        str(destino),
                    ]
                )
            self.assertEqual(codigo, 0)
            self.assertIn("Relatório de inventário", destino.read_text(encoding="utf-8"))

    def test_arquivo_inexistente_retorna_erro(self):
        erro = io.StringIO()
        with redirect_stderr(erro):
            codigo = main(["analisar", "nao-existe.csv"])
        self.assertEqual(codigo, 2)
        self.assertIn("Erro:", erro.getvalue())


if __name__ == "__main__":
    unittest.main()
