"""Interface de linha de comando.

Exemplos:
    python -m inventario_risco analisar data/inventario-ficticio.csv
    python -m inventario_risco analisar data/inventario-ficticio.json \
        --formato html --saida relatorio.html --data-referencia 2026-12-21
    python -m inventario_risco validar data/inventario-ficticio.csv
    python -m inventario_risco regras
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .loaders import importar_arquivo
from .models import Relatorio
from .normalize import parse_data
from .report import gerar_html, gerar_json, gerar_markdown
from .rules import avaliar_inventario

GERADORES = {"md": gerar_markdown, "html": gerar_html, "json": gerar_json}

TEXTO_REGRAS = """Regras de risco aplicadas (pontos somam até o teto de 100)

SO_FORA_SUPORTE                    30  sistema fora de suporte
ANTIVIRUS_AUSENTE_OU_DESATIVADO    25  antivírus ausente ou desativado
BACKUP_AUSENTE                     20  backup ausente
ANTIVIRUS_DESATUALIZADO            18  antivírus sem atualizar há mais de 14 dias
BACKUP_ATRASADO                    15  último backup há mais de 7 dias
USUARIO_ADMIN_LOCAL                15  uso diário com administrador local
DISCO_CHEIO                        15  disco com 90% ou mais de uso
ANTIVIRUS_NAO_CONFIRMADO           10  antivírus sem confirmação na coleta
BACKUP_NAO_CONFIRMADO              10  backup sem confirmação na coleta
SEM_RESPONSAVEL                    10  equipamento sem responsável
SO_NAO_INFORMADO                    8  sistema operacional não informado
DISCO_EM_ALERTA                     8  disco entre 80% e 89,9% de uso
DISCO_NAO_INFORMADO                 4  uso de disco não informado

Classificação: 0 a 9 baixo, 10 a 29 moderado, 30 a 54 alto, 55 ou mais crítico.
"""


def _data_referencia(texto: str | None) -> date:
    if not texto:
        return date.today()
    parsed = parse_data(texto)
    if parsed is None:
        raise ValueError("data de referência vazia")
    return parsed


def _montar_relatorio(caminho: str, referencia: date) -> Relatorio:
    importacao = importar_arquivo(caminho)
    return Relatorio(
        data_referencia=referencia,
        resultados=avaliar_inventario(importacao.ativos, referencia),
        erros_importacao=importacao.erros,
        duplicados_removidos=importacao.duplicados_removidos,
        fonte=str(caminho),
        dados_ficticios=importacao.dados_ficticios,
    )


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="inventario-risco",
        description="Importa inventário de TI (CSV/JSON), aplica regras de risco explicáveis e gera relatório.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)

    analisar = sub.add_parser("analisar", help="analisa o inventário e gera o relatório")
    analisar.add_argument("arquivo", help="arquivo .csv ou .json de inventário")
    analisar.add_argument("--formato", choices=sorted(GERADORES), default="md")
    analisar.add_argument("--saida", help="arquivo de saída; sem ele, imprime no terminal")
    analisar.add_argument(
        "--data-referencia",
        help="data usada nos prazos, AAAA-MM-DD; padrão: hoje. Fixe a data para reproduzir um relatório.",
    )

    validar = sub.add_parser("validar", help="só importa e mostra erros, sem gerar relatório")
    validar.add_argument("arquivo", help="arquivo .csv ou .json de inventário")

    sub.add_parser("regras", help="lista as regras, pontos e faixas de classificação")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    try:
        if args.comando == "regras":
            print(TEXTO_REGRAS)
            return 0
        if args.comando == "validar":
            importacao = importar_arquivo(args.arquivo)
            print(f"Ativos válidos: {len(importacao.ativos)}")
            print(f"Duplicados removidos: {importacao.duplicados_removidos}")
            print(f"Dados fictícios marcados na fonte: {'sim' if importacao.dados_ficticios else 'não'}")
            for erro in importacao.erros:
                print(f"ERRO {erro}", file=sys.stderr)
            return 1 if importacao.erros else 0
        referencia = _data_referencia(args.data_referencia)
        relatorio = _montar_relatorio(args.arquivo, referencia)
        conteudo = GERADORES[args.formato](relatorio)
        if args.saida:
            destino = Path(args.saida)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(conteudo, encoding="utf-8")
            print(
                f"Relatório gerado: {destino} "
                f"({relatorio.total_ativos} equipamentos, score médio {relatorio.score_medio})"
            )
        else:
            print(conteudo)
        return 0
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
