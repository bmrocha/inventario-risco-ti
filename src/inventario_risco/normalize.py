"""Normalização defensiva dos campos importados.

A entrada é tratada como não confiável: tipos errados, espaços, acentos em
valores enumerados, datas em dois formatos e percentuais como texto são
convertidos ou rejeitados com mensagem clara, nunca executados.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from typing import Any, Optional

from .models import Ativo

_VERDADEIROS = {"sim", "s", "true", "1", "yes", "y", "administrador", "admin"}
_FALSOS = {"nao", "n", "false", "0", "no", "", "usuario", "comum", "padrao"}

# Apelidos aceitos para os nomes de coluna, em português e inglês.
ALIASES: dict[str, tuple[str, ...]] = {
    "hostname": ("hostname", "host", "nome_equipamento", "equipamento", "computer_name"),
    "tipo": ("tipo", "type", "categoria"),
    "sistema_operacional": ("sistema_operacional", "so", "os", "operating_system"),
    "fim_suporte_so": ("fim_suporte_so", "os_support_end", "suporte_so_ate"),
    "antivirus_status": ("antivirus_status", "status_antivirus", "antivirus"),
    "antivirus_atualizado_em": (
        "antivirus_atualizado_em",
        "antivirus_updated_at",
        "ultima_atualizacao_antivirus",
    ),
    "backup_status": ("backup_status", "status_backup", "backup"),
    "ultimo_backup_em": ("ultimo_backup_em", "last_backup_at", "ultimo_backup"),
    "usuario_admin_local": (
        "usuario_admin_local",
        "admin_local",
        "local_admin",
        "usuario_administrador",
    ),
    "disco_uso_percentual": (
        "disco_uso_percentual",
        "uso_disco",
        "disk_usage_percent",
        "disco_percentual",
    ),
    "responsavel": ("responsavel", "owner", "usuario_responsavel"),
    "setor": ("setor", "department", "departamento"),
    "numero_serie": ("numero_serie", "serial", "serial_number"),
    "coletado_em": ("coletado_em", "collected_at", "data_coleta"),
}


def sem_acento(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normalizado if not unicodedata.combining(c))


def texto_limpo(valor: Any, limite: int = 200) -> str:
    if valor is None:
        return ""
    texto = re.sub(r"\s+", " ", str(valor)).strip()
    return texto[:limite]


def enum_limpo(valor: Any) -> str:
    return sem_acento(texto_limpo(valor)).lower().replace(" ", "_").replace("-", "_")


def parse_bool(valor: Any) -> bool:
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        return valor != 0
    texto = enum_limpo(valor)
    if texto in _VERDADEIROS:
        return True
    if texto in _FALSOS:
        return False
    raise ValueError(f"valor booleano não reconhecido: {valor!r}")


def parse_data(valor: Any) -> Optional[date]:
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(texto[:19], formato).date()
        except ValueError:
            continue
    raise ValueError(f"data não reconhecida: {valor!r} (use AAAA-MM-DD ou DD/MM/AAAA)")


def parse_percentual(valor: Any) -> Optional[float]:
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        numero = float(valor)
    else:
        texto = str(valor).strip().replace("%", "").replace(",", ".")
        try:
            numero = float(texto)
        except ValueError as exc:
            raise ValueError(f"percentual não reconhecido: {valor!r}") from exc
    # Aceita fração 0..1 vinda de planilha e converte para 0..100.
    if 0 < numero <= 1:
        numero *= 100
    if not 0 <= numero <= 100:
        raise ValueError(f"percentual fora do intervalo 0 a 100: {valor!r}")
    return round(numero, 1)


def _pegar(registro: dict[str, Any], campo: str) -> Any:
    chaves = {enum_limpo(k): v for k, v in registro.items()}
    for apelido in ALIASES[campo]:
        if apelido in chaves:
            return chaves[apelido]
    return None


def normalizar_registro(registro: dict[str, Any], linha: Optional[int] = None) -> Ativo:
    if not isinstance(registro, dict):
        raise ValueError("registro não é um objeto")
    hostname = texto_limpo(_pegar(registro, "hostname"), limite=80)
    if not hostname:
        raise ValueError("hostname ausente")
    return Ativo(
        hostname=hostname,
        tipo=enum_limpo(_pegar(registro, "tipo")) or "desconhecido",
        sistema_operacional=texto_limpo(_pegar(registro, "sistema_operacional"), limite=80),
        fim_suporte_so=parse_data(_pegar(registro, "fim_suporte_so")),
        antivirus_status=enum_limpo(_pegar(registro, "antivirus_status")) or "desconhecido",
        antivirus_atualizado_em=parse_data(_pegar(registro, "antivirus_atualizado_em")),
        backup_status=enum_limpo(_pegar(registro, "backup_status")) or "desconhecido",
        ultimo_backup_em=parse_data(_pegar(registro, "ultimo_backup_em")),
        usuario_admin_local=parse_bool(_pegar(registro, "usuario_admin_local") or False),
        disco_uso_percentual=parse_percentual(_pegar(registro, "disco_uso_percentual")),
        responsavel=texto_limpo(_pegar(registro, "responsavel"), limite=80),
        setor=texto_limpo(_pegar(registro, "setor"), limite=80),
        numero_serie=texto_limpo(_pegar(registro, "numero_serie"), limite=60),
        coletado_em=parse_data(_pegar(registro, "coletado_em")),
        linha_origem=linha,
    )


def deduplicar(ativos: list[Ativo]) -> tuple[list[Ativo], int]:
    """Mantém a coleta mais recente de cada equipamento."""
    escolhidos: dict[str, Ativo] = {}
    removidos = 0
    for ativo in ativos:
        chave = ativo.chave_deduplicacao
        anterior = escolhidos.get(chave)
        if anterior is None:
            escolhidos[chave] = ativo
            continue
        removidos += 1
        data_nova = ativo.coletado_em or date.min
        data_antiga = anterior.coletado_em or date.min
        if data_nova >= data_antiga:
            escolhidos[chave] = ativo
    ordenados = sorted(escolhidos.values(), key=lambda a: a.hostname.upper())
    return ordenados, removidos
