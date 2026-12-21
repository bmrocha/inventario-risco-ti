"""Regras de risco claras, auditáveis e explicáveis.

Cada regra devolve no máximo um achado por ativo, com pontos, evidência
concreta e recomendação. Não há modelo de caixa-preta: o score é a soma
dos pontos das regras que dispararam, limitada a 100.
"""

from __future__ import annotations

import re
from datetime import date

from .models import Achado, Ativo, ResultadoAtivo
from .normalize import sem_acento

# Sistemas sabidamente fora de suporte. A data fim_suporte_so, quando
# informada, tem prioridade sobre esta lista.
SO_FORA_DE_SUPORTE = (
    "windows xp",
    "windows vista",
    "windows 7",
    "windows 8",
    "windows 8.1",
    "windows server 2003",
    "windows server 2008",
    "windows server 2012",
    "ubuntu 14.04",
    "ubuntu 16.04",
    "ubuntu 18.04",
    "debian 8",
    "debian 9",
    "debian 10",
    "centos 6",
    "centos 7",
)

ANTIVIRUS_OK = {"ativo", "ok", "atualizado", "protegido", "enabled", "active"}
ANTIVIRUS_RUIM = {"ausente", "desativado", "inativo", "desatualizado", "disabled", "none"}
BACKUP_OK = {"ok", "ativo", "configurado", "sucesso", "enabled", "active"}
BACKUP_RUIM = {"ausente", "sem_backup", "desativado", "falha", "erro", "none", "disabled"}

LIMITE_ANTIVIRUS_DIAS = 14
LIMITE_BACKUP_DIAS = 7
LIMITE_DISCO_ALERTA = 80.0
LIMITE_DISCO_CRITICO = 90.0


def _dias_desde(data: date | None, referencia: date) -> int | None:
    if data is None:
        return None
    return (referencia - data).days


def regra_so_fora_de_suporte(ativo: Ativo, referencia: date) -> Achado | None:
    if ativo.fim_suporte_so is not None:
        if ativo.fim_suporte_so < referencia:
            return Achado(
                codigo="SO_FORA_SUPORTE",
                titulo="Sistema operacional fora de suporte",
                severidade="critica",
                pontos=30,
                evidencia=(
                    f"{ativo.sistema_operacional or 'SO não informado'} com suporte "
                    f"encerrado em {ativo.fim_suporte_so.isoformat()}"
                ),
                recomendacao="Planejar atualização ou substituição e isolar o equipamento até lá.",
            )
        return None
    so = sem_acento(ativo.sistema_operacional).lower()
    for conhecido in SO_FORA_DE_SUPORTE:
        # Fronteira de palavra para "windows 8" não casar com "windows 8.1" errado
        # e "windows 7" não casar com um hipotético "windows 70".
        if re.search(rf"(?<![\w.]){re.escape(conhecido)}(?![\w])", so):
            return Achado(
                codigo="SO_FORA_SUPORTE",
                titulo="Sistema operacional fora de suporte",
                severidade="critica",
                pontos=30,
                evidencia=f"{ativo.sistema_operacional} consta na lista de sistemas sem suporte",
                recomendacao="Planejar atualização ou substituição e isolar o equipamento até lá.",
            )
    if not so:
        return Achado(
            codigo="SO_NAO_INFORMADO",
            titulo="Sistema operacional não informado",
            severidade="media",
            pontos=8,
            evidencia="campo sistema_operacional vazio na coleta",
            recomendacao="Completar a coleta para confirmar se o sistema ainda recebe correções.",
        )
    return None


def regra_antivirus(ativo: Ativo, referencia: date) -> Achado | None:
    status = ativo.antivirus_status
    dias = _dias_desde(ativo.antivirus_atualizado_em, referencia)
    if status in ANTIVIRUS_RUIM:
        return Achado(
            codigo="ANTIVIRUS_AUSENTE_OU_DESATIVADO",
            titulo="Antivírus ausente ou desativado",
            severidade="critica",
            pontos=25,
            evidencia=f"status informado: {status}",
            recomendacao="Instalar ou reativar a proteção e confirmar a primeira varredura.",
        )
    if dias is not None and dias > LIMITE_ANTIVIRUS_DIAS:
        return Achado(
            codigo="ANTIVIRUS_DESATUALIZADO",
            titulo="Antivírus desatualizado",
            severidade="alta",
            pontos=18,
            evidencia=f"última atualização há {dias} dias ({ativo.antivirus_atualizado_em})",
            recomendacao="Forçar atualização das definições e investigar por que ela parou.",
        )
    if status not in ANTIVIRUS_OK and dias is None:
        return Achado(
            codigo="ANTIVIRUS_NAO_CONFIRMADO",
            titulo="Antivírus não confirmado",
            severidade="media",
            pontos=10,
            evidencia=f"status '{status}' sem data de atualização",
            recomendacao="Confirmar presença, estado e data de atualização da proteção.",
        )
    return None


def regra_backup(ativo: Ativo, referencia: date) -> Achado | None:
    status = ativo.backup_status
    dias = _dias_desde(ativo.ultimo_backup_em, referencia)
    if status in BACKUP_RUIM:
        return Achado(
            codigo="BACKUP_AUSENTE",
            titulo="Backup ausente",
            severidade="alta",
            pontos=20,
            evidencia=f"status informado: {status}",
            recomendacao="Configurar backup, executar a primeira cópia e testar a restauração.",
        )
    if dias is not None and dias > LIMITE_BACKUP_DIAS:
        return Achado(
            codigo="BACKUP_ATRASADO",
            titulo="Backup atrasado",
            severidade="alta",
            pontos=15,
            evidencia=f"último backup há {dias} dias ({ativo.ultimo_backup_em})",
            recomendacao="Verificar a rotina, corrigir a falha e confirmar uma cópia recente.",
        )
    if status not in BACKUP_OK and dias is None:
        return Achado(
            codigo="BACKUP_NAO_CONFIRMADO",
            titulo="Backup não confirmado",
            severidade="media",
            pontos=10,
            evidencia=f"status '{status}' sem data do último backup",
            recomendacao="Confirmar se existe backup e registrar a data da última cópia válida.",
        )
    return None


def regra_admin_local(ativo: Ativo, referencia: date) -> Achado | None:
    if not ativo.usuario_admin_local:
        return None
    return Achado(
        codigo="USUARIO_ADMIN_LOCAL",
        titulo="Usuário com administrador local",
        severidade="alta",
        pontos=15,
        evidencia="conta de uso diário com privilégio de administrador local",
        recomendacao="Remover o privilégio do uso diário e manter conta administrativa separada e controlada.",
    )


def regra_disco(ativo: Ativo, referencia: date) -> Achado | None:
    uso = ativo.disco_uso_percentual
    if uso is None:
        return Achado(
            codigo="DISCO_NAO_INFORMADO",
            titulo="Uso de disco não informado",
            severidade="baixa",
            pontos=4,
            evidencia="campo disco_uso_percentual vazio na coleta",
            recomendacao="Completar a coleta de capacidade do disco.",
        )
    if uso >= LIMITE_DISCO_CRITICO:
        return Achado(
            codigo="DISCO_CHEIO",
            titulo="Disco quase cheio",
            severidade="alta",
            pontos=15,
            evidencia=f"uso de disco em {uso:.1f}%",
            recomendacao="Liberar espaço, revisar arquivos grandes e planejar ampliação se o uso for legítimo.",
        )
    if uso >= LIMITE_DISCO_ALERTA:
        return Achado(
            codigo="DISCO_EM_ALERTA",
            titulo="Disco em nível de alerta",
            severidade="media",
            pontos=8,
            evidencia=f"uso de disco em {uso:.1f}%",
            recomendacao="Monitorar o crescimento e liberar espaço antes de virar indisponibilidade.",
        )
    return None


def regra_responsavel(ativo: Ativo, referencia: date) -> Achado | None:
    if ativo.responsavel.strip():
        return None
    return Achado(
        codigo="SEM_RESPONSAVEL",
        titulo="Equipamento sem responsável",
        severidade="media",
        pontos=10,
        evidencia="campo responsavel vazio",
        recomendacao="Atribuir um responsável ou registrar o equipamento como compartilhado, com setor dono.",
    )


REGRAS = (
    regra_so_fora_de_suporte,
    regra_antivirus,
    regra_backup,
    regra_admin_local,
    regra_disco,
    regra_responsavel,
)


def avaliar_ativo(ativo: Ativo, referencia: date) -> ResultadoAtivo:
    achados = [a for regra in REGRAS if (a := regra(ativo, referencia)) is not None]
    achados.sort(key=lambda a: (-a.pontos, a.codigo))
    return ResultadoAtivo(ativo=ativo, achados=achados)


def avaliar_inventario(ativos: list[Ativo], referencia: date) -> list[ResultadoAtivo]:
    resultados = [avaliar_ativo(a, referencia) for a in ativos]
    resultados.sort(key=lambda r: (-r.score, r.ativo.hostname.upper()))
    return resultados
