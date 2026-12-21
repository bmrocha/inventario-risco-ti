"""Geração de relatório em Markdown, HTML simples e JSON.

Todo texto vindo do inventário é escapado antes de entrar no HTML e as
barras verticais são neutralizadas no Markdown, para um hostname malicioso
não quebrar nem injetar conteúdo no relatório.
"""

from __future__ import annotations

import html
import json

from .models import Relatorio

ROTULOS = {
    "critico": "Crítico",
    "alto": "Alto",
    "moderado": "Moderado",
    "baixo": "Baixo",
}

TITULOS_REGRA = {
    "SO_FORA_SUPORTE": "Sistema fora de suporte",
    "SO_NAO_INFORMADO": "Sistema não informado",
    "ANTIVIRUS_AUSENTE_OU_DESATIVADO": "Antivírus ausente ou desativado",
    "ANTIVIRUS_DESATUALIZADO": "Antivírus desatualizado",
    "ANTIVIRUS_NAO_CONFIRMADO": "Antivírus não confirmado",
    "BACKUP_AUSENTE": "Backup ausente",
    "BACKUP_ATRASADO": "Backup atrasado",
    "BACKUP_NAO_CONFIRMADO": "Backup não confirmado",
    "USUARIO_ADMIN_LOCAL": "Administrador local",
    "DISCO_CHEIO": "Disco quase cheio",
    "DISCO_EM_ALERTA": "Disco em alerta",
    "DISCO_NAO_INFORMADO": "Disco não informado",
    "SEM_RESPONSAVEL": "Sem responsável",
}


def _md(texto: object) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def _aviso_ficticio(relatorio: Relatorio) -> str:
    if relatorio.dados_ficticios:
        return "Base fictícia de demonstração. Nenhum equipamento, pessoa ou empresa real consta neste relatório."
    return "Confira a origem dos dados antes de compartilhar este relatório."


def gerar_markdown(relatorio: Relatorio) -> str:
    contagem = relatorio.contagem_por_classificacao()
    linhas: list[str] = [
        "# Relatório de inventário e risco de TI",
        "",
        f"Data de referência: {relatorio.data_referencia.isoformat()}",
        "",
        f"> {_aviso_ficticio(relatorio)}",
        "",
        "## Resumo",
        "",
        f"Equipamentos analisados: {relatorio.total_ativos}. "
        f"Score médio de risco: {relatorio.score_medio} de 100. "
        f"Duplicados removidos na importação: {relatorio.duplicados_removidos}.",
        "",
        "| Classificação | Equipamentos |",
        "| --- | ---: |",
    ]
    for chave in ("critico", "alto", "moderado", "baixo"):
        linhas.append(f"| {ROTULOS[chave]} | {contagem[chave]} |")

    linhas += ["", "## Achados mais frequentes", ""]
    por_regra = relatorio.contagem_por_regra()
    if por_regra:
        linhas += ["| Achado | Ocorrências |", "| --- | ---: |"]
        for codigo, total in por_regra.items():
            linhas.append(f"| {_md(TITULOS_REGRA.get(codigo, codigo))} | {total} |")
    else:
        linhas.append("Nenhum achado nas regras aplicadas.")

    linhas += [
        "",
        "## Equipamentos por prioridade",
        "",
        "| Equipamento | Setor | Score | Classificação | Principais achados |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for resultado in relatorio.resultados:
        principais = "; ".join(a.titulo for a in resultado.achados[:3]) or "sem achados"
        linhas.append(
            f"| {_md(resultado.ativo.hostname)} | {_md(resultado.ativo.setor or 'não informado')} "
            f"| {resultado.score} | {ROTULOS[resultado.classificacao]} | {_md(principais)} |"
        )

    linhas += ["", "## Detalhe explicável por equipamento", ""]
    for resultado in relatorio.resultados:
        ativo = resultado.ativo
        linhas.append(
            f"### {_md(ativo.hostname)} — score {resultado.score} ({ROTULOS[resultado.classificacao]})"
        )
        linhas.append("")
        linhas.append(
            f"Sistema: {_md(ativo.sistema_operacional or 'não informado')}. "
            f"Setor: {_md(ativo.setor or 'não informado')}. "
            f"Responsável: {_md(ativo.responsavel or 'não informado')}."
        )
        linhas.append("")
        if not resultado.achados:
            linhas += ["Nenhuma regra disparou para este equipamento.", ""]
            continue
        for achado in resultado.achados:
            linhas.append(
                f"- **{_md(achado.titulo)}** ({achado.pontos} pontos, severidade {achado.severidade}). "
                f"Evidência: {_md(achado.evidencia)}. Recomendação: {_md(achado.recomendacao)}"
            )
        linhas.append("")

    if relatorio.erros_importacao:
        linhas += ["## Linhas rejeitadas na importação", ""]
        linhas += [f"- {_md(erro)}" for erro in relatorio.erros_importacao]
        linhas.append("")

    linhas += [
        "## Como ler o score",
        "",
        "O score é a soma dos pontos das regras que dispararam, limitada a 100. "
        "Ele serve para ordenar a fila de correção, não para declarar que um "
        "equipamento está seguro. Ausência de achado significa apenas que as "
        "regras desta demonstração não encontraram problema nos campos coletados.",
        "",
    ]
    return "\n".join(linhas)


def gerar_html(relatorio: Relatorio) -> str:
    contagem = relatorio.contagem_por_classificacao()
    e = html.escape
    cartoes = "".join(
        f'<div class="cartao {chave}"><span>{contagem[chave]}</span><small>{ROTULOS[chave]}</small></div>'
        for chave in ("critico", "alto", "moderado", "baixo")
    )
    linhas_tabela = []
    detalhes = []
    for resultado in relatorio.resultados:
        ativo = resultado.ativo
        principais = "; ".join(a.titulo for a in resultado.achados[:3]) or "sem achados"
        linhas_tabela.append(
            "<tr>"
            f"<td>{e(ativo.hostname)}</td><td>{e(ativo.setor or 'não informado')}</td>"
            f"<td class='num'>{resultado.score}</td>"
            f"<td>{ROTULOS[resultado.classificacao]}</td><td>{e(principais)}</td></tr>"
        )
        itens = "".join(
            f"<li><strong>{e(a.titulo)}</strong> ({a.pontos} pontos). "
            f"Evidência: {e(a.evidencia)}. Recomendação: {e(a.recomendacao)}</li>"
            for a in resultado.achados
        ) or "<li>Nenhuma regra disparou para este equipamento.</li>"
        detalhes.append(
            f"<section><h3>{e(ativo.hostname)} — score {resultado.score} "
            f"({ROTULOS[resultado.classificacao]})</h3><ul>{itens}</ul></section>"
        )
    erros = ""
    if relatorio.erros_importacao:
        erros = "<h2>Linhas rejeitadas na importação</h2><ul>" + "".join(
            f"<li>{e(erro)}</li>" for erro in relatorio.erros_importacao
        ) + "</ul>"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório de inventário e risco de TI</title>
<style>
body{{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#faf7f1;color:#262019;margin:0;padding:32px 20px;line-height:1.55}}
main{{max-width:920px;margin:0 auto}}
h1{{font-size:32px;line-height:1.15;margin:0 0 8px}}
h2{{margin-top:36px;border-top:2px solid #262019;padding-top:16px}}
.aviso{{background:#fff3d6;border-left:4px solid #b45309;padding:12px 16px}}
.cartoes{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:20px 0}}
.cartao{{background:#fffdf8;border:1px solid #ddd2bf;padding:16px}}
.cartao span{{display:block;font-size:34px;font-weight:700}}
.cartao.critico span{{color:#9f1d1d}}.cartao.alto span{{color:#b45309}}
table{{width:100%;border-collapse:collapse;background:#fffdf8}}
th,td{{border:1px solid #ddd2bf;padding:9px 10px;text-align:left;vertical-align:top}}
th{{background:#f0e7d6}}.num{{text-align:right;font-weight:700}}
@media(max-width:640px){{table{{font-size:14px}}th,td{{padding:7px}}}}
</style>
</head>
<body><main>
<h1>Relatório de inventário e risco de TI</h1>
<p>Data de referência: {relatorio.data_referencia.isoformat()} · Equipamentos: {relatorio.total_ativos} · Score médio: {relatorio.score_medio} de 100</p>
<p class="aviso">{e(_aviso_ficticio(relatorio))}</p>
<div class="cartoes">{cartoes}</div>
<h2>Equipamentos por prioridade</h2>
<table><thead><tr><th>Equipamento</th><th>Setor</th><th>Score</th><th>Classificação</th><th>Principais achados</th></tr></thead>
<tbody>{''.join(linhas_tabela)}</tbody></table>
<h2>Detalhe explicável</h2>
{''.join(detalhes)}
{erros}
<h2>Como ler o score</h2>
<p>O score é a soma dos pontos das regras que dispararam, limitada a 100. Ele ordena a fila de correção; não declara que um equipamento está seguro.</p>
</main></body></html>
"""


def gerar_json(relatorio: Relatorio) -> str:
    dados = {
        "data_referencia": relatorio.data_referencia.isoformat(),
        "dados_ficticios": relatorio.dados_ficticios,
        "total_ativos": relatorio.total_ativos,
        "score_medio": relatorio.score_medio,
        "duplicados_removidos": relatorio.duplicados_removidos,
        "contagem_por_classificacao": relatorio.contagem_por_classificacao(),
        "contagem_por_regra": relatorio.contagem_por_regra(),
        "erros_importacao": relatorio.erros_importacao,
        "ativos": [
            {
                "hostname": r.ativo.hostname,
                "setor": r.ativo.setor,
                "sistema_operacional": r.ativo.sistema_operacional,
                "score": r.score,
                "classificacao": r.classificacao,
                "achados": [
                    {
                        "codigo": a.codigo,
                        "titulo": a.titulo,
                        "severidade": a.severidade,
                        "pontos": a.pontos,
                        "evidencia": a.evidencia,
                        "recomendacao": a.recomendacao,
                    }
                    for a in r.achados
                ],
            }
            for r in relatorio.resultados
        ],
    }
    return json.dumps(dados, ensure_ascii=False, indent=2) + "\n"
