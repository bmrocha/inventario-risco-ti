"""Modelos de dados do inventário e dos achados de risco."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(slots=True)
class Ativo:
    """Um equipamento normalizado a partir de CSV ou JSON."""

    hostname: str
    tipo: str = "desconhecido"
    sistema_operacional: str = ""
    fim_suporte_so: Optional[date] = None
    antivirus_status: str = "desconhecido"
    antivirus_atualizado_em: Optional[date] = None
    backup_status: str = "desconhecido"
    ultimo_backup_em: Optional[date] = None
    usuario_admin_local: bool = False
    disco_uso_percentual: Optional[float] = None
    responsavel: str = ""
    setor: str = ""
    numero_serie: str = ""
    coletado_em: Optional[date] = None
    linha_origem: Optional[int] = None

    @property
    def chave_deduplicacao(self) -> str:
        serie = self.numero_serie.strip().upper()
        if serie:
            return f"serie:{serie}"
        return f"host:{self.hostname.strip().upper()}"


@dataclass(slots=True, frozen=True)
class Achado:
    """Um risco encontrado, com evidência e recomendação explicáveis."""

    codigo: str
    titulo: str
    severidade: str  # critica | alta | media | baixa
    pontos: int
    evidencia: str
    recomendacao: str


@dataclass(slots=True)
class ResultadoAtivo:
    ativo: Ativo
    achados: list[Achado] = field(default_factory=list)

    @property
    def score(self) -> int:
        """Score de 0 a 100. É a soma dos pontos, limitada a 100."""
        return min(100, sum(a.pontos for a in self.achados))

    @property
    def classificacao(self) -> str:
        return classificar_score(self.score)


def classificar_score(score: int) -> str:
    if score >= 55:
        return "critico"
    if score >= 30:
        return "alto"
    if score >= 10:
        return "moderado"
    return "baixo"


@dataclass(slots=True)
class Relatorio:
    data_referencia: date
    resultados: list[ResultadoAtivo]
    erros_importacao: list[str] = field(default_factory=list)
    duplicados_removidos: int = 0
    fonte: str = ""
    dados_ficticios: bool = False

    @property
    def total_ativos(self) -> int:
        return len(self.resultados)

    @property
    def score_medio(self) -> float:
        if not self.resultados:
            return 0.0
        return round(sum(r.score for r in self.resultados) / len(self.resultados), 1)

    def contagem_por_classificacao(self) -> dict[str, int]:
        contagem = {"critico": 0, "alto": 0, "moderado": 0, "baixo": 0}
        for resultado in self.resultados:
            contagem[resultado.classificacao] += 1
        return contagem

    def contagem_por_regra(self) -> dict[str, int]:
        contagem: dict[str, int] = {}
        for resultado in self.resultados:
            for achado in resultado.achados:
                contagem[achado.codigo] = contagem.get(achado.codigo, 0) + 1
        return dict(sorted(contagem.items(), key=lambda item: (-item[1], item[0])))
