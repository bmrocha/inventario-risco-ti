import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inventario_risco.models import Ativo, classificar_score
from inventario_risco.rules import avaliar_ativo, avaliar_inventario

REF = date(2026, 12, 21)


def ativo_saudavel(**mudancas) -> Ativo:
    base = dict(
        hostname="PC-FICTICIO-OK",
        sistema_operacional="Windows 11 Pro",
        fim_suporte_so=date(2031, 10, 14),
        antivirus_status="ativo",
        antivirus_atualizado_em=date(2026, 12, 20),
        backup_status="ok",
        ultimo_backup_em=date(2026, 12, 20),
        usuario_admin_local=False,
        disco_uso_percentual=50.0,
        responsavel="Pessoa Fictícia",
        setor="Setor Fictício",
    )
    base.update(mudancas)
    return Ativo(**base)


def codigos(resultado):
    return {a.codigo for a in resultado.achados}


class TestRegras(unittest.TestCase):
    def test_ativo_saudavel_sem_achados(self):
        resultado = avaliar_ativo(ativo_saudavel(), REF)
        self.assertEqual(resultado.score, 0)
        self.assertEqual(resultado.classificacao, "baixo")
        self.assertEqual(resultado.achados, [])

    def test_so_fora_de_suporte_por_data(self):
        r = avaliar_ativo(ativo_saudavel(fim_suporte_so=date(2025, 10, 14)), REF)
        self.assertIn("SO_FORA_SUPORTE", codigos(r))
        self.assertEqual(r.score, 30)

    def test_so_fora_de_suporte_por_lista(self):
        r = avaliar_ativo(
            ativo_saudavel(sistema_operacional="Windows 7 Professional", fim_suporte_so=None), REF
        )
        self.assertIn("SO_FORA_SUPORTE", codigos(r))

    def test_windows_11_nao_casa_com_lista_antiga(self):
        r = avaliar_ativo(ativo_saudavel(fim_suporte_so=None), REF)
        self.assertNotIn("SO_FORA_SUPORTE", codigos(r))

    def test_antivirus_desatualizado(self):
        r = avaliar_ativo(ativo_saudavel(antivirus_atualizado_em=date(2026, 11, 20)), REF)
        self.assertIn("ANTIVIRUS_DESATUALIZADO", codigos(r))

    def test_antivirus_no_limite_nao_dispara(self):
        r = avaliar_ativo(ativo_saudavel(antivirus_atualizado_em=date(2026, 12, 7)), REF)
        self.assertNotIn("ANTIVIRUS_DESATUALIZADO", codigos(r))

    def test_antivirus_desativado(self):
        r = avaliar_ativo(ativo_saudavel(antivirus_status="desativado"), REF)
        self.assertIn("ANTIVIRUS_AUSENTE_OU_DESATIVADO", codigos(r))

    def test_backup_ausente_e_atrasado(self):
        ausente = avaliar_ativo(ativo_saudavel(backup_status="ausente", ultimo_backup_em=None), REF)
        atrasado = avaliar_ativo(ativo_saudavel(ultimo_backup_em=date(2026, 12, 1)), REF)
        self.assertIn("BACKUP_AUSENTE", codigos(ausente))
        self.assertIn("BACKUP_ATRASADO", codigos(atrasado))

    def test_admin_local(self):
        r = avaliar_ativo(ativo_saudavel(usuario_admin_local=True), REF)
        self.assertIn("USUARIO_ADMIN_LOCAL", codigos(r))
        self.assertEqual(r.score, 15)

    def test_disco_alerta_e_critico(self):
        alerta = avaliar_ativo(ativo_saudavel(disco_uso_percentual=85), REF)
        critico = avaliar_ativo(ativo_saudavel(disco_uso_percentual=95), REF)
        self.assertIn("DISCO_EM_ALERTA", codigos(alerta))
        self.assertIn("DISCO_CHEIO", codigos(critico))

    def test_sem_responsavel(self):
        r = avaliar_ativo(ativo_saudavel(responsavel="  "), REF)
        self.assertIn("SEM_RESPONSAVEL", codigos(r))

    def test_campos_ausentes_geram_incerteza_explicita(self):
        r = avaliar_ativo(Ativo(hostname="DESCONHECIDO-FICTICIO"), REF)
        self.assertTrue(
            {"SO_NAO_INFORMADO", "ANTIVIRUS_NAO_CONFIRMADO", "BACKUP_NAO_CONFIRMADO",
             "DISCO_NAO_INFORMADO", "SEM_RESPONSAVEL"} <= codigos(r)
        )

    def test_score_limitado_a_100_e_explicavel(self):
        r = avaliar_ativo(
            ativo_saudavel(
                sistema_operacional="Windows 7",
                fim_suporte_so=None,
                antivirus_status="ausente",
                backup_status="ausente",
                ultimo_backup_em=None,
                usuario_admin_local=True,
                disco_uso_percentual=99,
                responsavel="",
            ),
            REF,
        )
        self.assertEqual(r.score, 100)
        self.assertEqual(r.classificacao, "critico")
        for achado in r.achados:
            self.assertTrue(achado.evidencia)
            self.assertTrue(achado.recomendacao)
            self.assertGreater(achado.pontos, 0)

    def test_faixas_de_classificacao(self):
        self.assertEqual(classificar_score(0), "baixo")
        self.assertEqual(classificar_score(9), "baixo")
        self.assertEqual(classificar_score(10), "moderado")
        self.assertEqual(classificar_score(30), "alto")
        self.assertEqual(classificar_score(55), "critico")

    def test_ordenacao_por_prioridade(self):
        resultados = avaliar_inventario(
            [ativo_saudavel(hostname="PC-B"), ativo_saudavel(hostname="PC-A", usuario_admin_local=True)],
            REF,
        )
        self.assertEqual(resultados[0].ativo.hostname, "PC-A")


if __name__ == "__main__":
    unittest.main()
