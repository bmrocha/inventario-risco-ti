"""Importação de inventário em CSV ou JSON, com limites de segurança."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field
from pathlib import Path

from .models import Ativo
from .normalize import deduplicar, normalizar_registro

TAMANHO_MAXIMO_BYTES = 10 * 1024 * 1024  # 10 MiB, suficiente para a demonstração
MAX_REGISTROS = 50_000


@dataclass(slots=True)
class ResultadoImportacao:
    ativos: list[Ativo]
    erros: list[str] = field(default_factory=list)
    duplicados_removidos: int = 0
    dados_ficticios: bool = False


def _detectar_ficticio(texto: str) -> bool:
    cabecalho = texto[:2000].lower()
    return "ficticio" in cabecalho or "fictício" in cabecalho or "fictional" in cabecalho


def importar_csv(texto: str) -> ResultadoImportacao:
    linhas = [l for l in texto.splitlines() if not l.lstrip().startswith("#")]
    if not linhas:
        raise ValueError("arquivo CSV vazio")
    # Planilhas brasileiras costumam exportar com ponto e vírgula.
    amostra = "\n".join(linhas[:5])
    try:
        dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t")
        delimitador = dialeto.delimiter
    except csv.Error:
        delimitador = ";" if amostra.count(";") > amostra.count(",") else ","
    leitor = csv.DictReader(io.StringIO("\n".join(linhas)), delimiter=delimitador)
    if not leitor.fieldnames:
        raise ValueError("CSV sem cabeçalho")
    ativos: list[Ativo] = []
    erros: list[str] = []
    for numero, registro in enumerate(leitor, start=2):
        if numero - 1 > MAX_REGISTROS:
            erros.append(f"limite de {MAX_REGISTROS} registros atingido; restante ignorado")
            break
        if registro is None or all(not str(v or "").strip() for v in registro.values()):
            continue
        try:
            ativos.append(normalizar_registro(dict(registro), linha=numero))
        except ValueError as exc:
            erros.append(f"linha {numero}: {exc}")
    unicos, removidos = deduplicar(ativos)
    return ResultadoImportacao(unicos, erros, removidos, _detectar_ficticio(texto))


def importar_json(texto: str) -> ResultadoImportacao:
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido: {exc.msg} na linha {exc.lineno}") from exc
    ficticio = _detectar_ficticio(texto)
    if isinstance(dados, dict):
        ficticio = ficticio or bool(dados.get("dados_ficticios") or dados.get("fictional_data"))
        registros = dados.get("ativos") or dados.get("assets") or dados.get("inventario")
        if registros is None:
            raise ValueError("JSON deve ser uma lista ou conter a chave 'ativos'")
    else:
        registros = dados
    if not isinstance(registros, list):
        raise ValueError("a lista de ativos do JSON não é uma lista")
    if len(registros) > MAX_REGISTROS:
        raise ValueError(f"limite de {MAX_REGISTROS} registros excedido")
    ativos: list[Ativo] = []
    erros: list[str] = []
    for indice, registro in enumerate(registros, start=1):
        try:
            ativos.append(normalizar_registro(registro, linha=indice))
        except ValueError as exc:
            erros.append(f"registro {indice}: {exc}")
    unicos, removidos = deduplicar(ativos)
    return ResultadoImportacao(unicos, erros, removidos, ficticio)


def importar_arquivo(caminho: str | Path) -> ResultadoImportacao:
    path = Path(caminho)
    if not path.is_file():
        raise FileNotFoundError(f"arquivo não encontrado: {path}")
    if path.stat().st_size > TAMANHO_MAXIMO_BYTES:
        raise ValueError("arquivo acima do limite de 10 MiB desta demonstração")
    texto = path.read_text(encoding="utf-8-sig")
    sufixo = path.suffix.lower()
    if sufixo == ".csv":
        return importar_csv(texto)
    if sufixo == ".json":
        return importar_json(texto)
    raise ValueError("formato não suportado: use .csv ou .json")
