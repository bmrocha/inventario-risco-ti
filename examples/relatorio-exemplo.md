# Relatório de inventário e risco de TI

Data de referência: 2026-12-21

> Base fictícia de demonstração. Nenhum equipamento, pessoa ou empresa real consta neste relatório.

## Resumo

Equipamentos analisados: 12. Score médio de risco: 32.9 de 100. Duplicados removidos na importação: 1.

| Classificação | Equipamentos |
| --- | ---: |
| Crítico | 3 |
| Alto | 3 |
| Moderado | 3 |
| Baixo | 3 |

## Achados mais frequentes

| Achado | Ocorrências |
| --- | ---: |
| Administrador local | 4 |
| Backup atrasado | 3 |
| Sem responsável | 3 |
| Sistema fora de suporte | 3 |
| Antivírus não confirmado | 2 |
| Backup ausente | 2 |
| Backup não confirmado | 2 |
| Disco quase cheio | 2 |
| Disco em alerta | 2 |
| Disco não informado | 2 |
| Antivírus ausente ou desativado | 1 |
| Antivírus desatualizado | 1 |
| Sistema não informado | 1 |

## Equipamentos por prioridade

| Equipamento | Setor | Score | Classificação | Principais achados |
| --- | --- | ---: | --- | --- |
| PC-FICTICIO-004 | Estoque Fictício | 100 | Crítico | Sistema operacional fora de suporte; Antivírus ausente ou desativado; Backup ausente |
| PC-FICTICIO-008 | Laboratório Fictício | 78 | Crítico | Sistema operacional fora de suporte; Backup atrasado; Usuário com administrador local |
| NB-FICTICIO-003 | Comercial Fictício | 56 | Crítico | Antivírus desatualizado; Backup atrasado; Usuário com administrador local |
| IMP-FICTICIA-010 | Recepção Fictícia | 42 | Alto | Antivírus não confirmado; Backup não confirmado; Equipamento sem responsável |
| PC-FICTICIO-002 | Financeiro Fictício | 30 | Alto | Sistema operacional fora de suporte |
| PC-FICTICIO-011 | Financeiro Fictício | 30 | Alto | Backup atrasado; Disco quase cheio |
| PC-FICTICIO-006 | Atendimento Fictício | 24 | Moderado | Antivírus não confirmado; Backup não confirmado; Uso de disco não informado |
| NB-FICTICIO-007 | Comercial Fictício | 20 | Moderado | Backup ausente |
| NB-FICTICIO-012 | Gestão Fictícia | 15 | Moderado | Usuário com administrador local |
| PC-FICTICIO-001 | Administrativo Fictício | 0 | Baixo | sem achados |
| PC-FICTICIO-009 | Administrativo Fictício | 0 | Baixo | sem achados |
| SRV-FICTICIO-005 | Infraestrutura Fictícia | 0 | Baixo | sem achados |

## Detalhe explicável por equipamento

### PC-FICTICIO-004 — score 100 (Crítico)

Sistema: Windows 7 Professional. Setor: Estoque Fictício. Responsável: não informado.

- **Sistema operacional fora de suporte** (30 pontos, severidade critica). Evidência: Windows 7 Professional consta na lista de sistemas sem suporte. Recomendação: Planejar atualização ou substituição e isolar o equipamento até lá.
- **Antivírus ausente ou desativado** (25 pontos, severidade critica). Evidência: status informado: desativado. Recomendação: Instalar ou reativar a proteção e confirmar a primeira varredura.
- **Backup ausente** (20 pontos, severidade alta). Evidência: status informado: ausente. Recomendação: Configurar backup, executar a primeira cópia e testar a restauração.
- **Disco quase cheio** (15 pontos, severidade alta). Evidência: uso de disco em 93.0%. Recomendação: Liberar espaço, revisar arquivos grandes e planejar ampliação se o uso for legítimo.
- **Usuário com administrador local** (15 pontos, severidade alta). Evidência: conta de uso diário com privilégio de administrador local. Recomendação: Remover o privilégio do uso diário e manter conta administrativa separada e controlada.
- **Equipamento sem responsável** (10 pontos, severidade media). Evidência: campo responsavel vazio. Recomendação: Atribuir um responsável ou registrar o equipamento como compartilhado, com setor dono.

### PC-FICTICIO-008 — score 78 (Crítico)

Sistema: Ubuntu 18.04 LTS. Setor: Laboratório Fictício. Responsável: não informado.

- **Sistema operacional fora de suporte** (30 pontos, severidade critica). Evidência: Ubuntu 18.04 LTS consta na lista de sistemas sem suporte. Recomendação: Planejar atualização ou substituição e isolar o equipamento até lá.
- **Backup atrasado** (15 pontos, severidade alta). Evidência: último backup há 9 dias (2026-12-12). Recomendação: Verificar a rotina, corrigir a falha e confirmar uma cópia recente.
- **Usuário com administrador local** (15 pontos, severidade alta). Evidência: conta de uso diário com privilégio de administrador local. Recomendação: Remover o privilégio do uso diário e manter conta administrativa separada e controlada.
- **Equipamento sem responsável** (10 pontos, severidade media). Evidência: campo responsavel vazio. Recomendação: Atribuir um responsável ou registrar o equipamento como compartilhado, com setor dono.
- **Disco em nível de alerta** (8 pontos, severidade media). Evidência: uso de disco em 88.0%. Recomendação: Monitorar o crescimento e liberar espaço antes de virar indisponibilidade.

### NB-FICTICIO-003 — score 56 (Crítico)

Sistema: Windows 11 Pro. Setor: Comercial Fictício. Responsável: Pessoa Fictícia 03.

- **Antivírus desatualizado** (18 pontos, severidade alta). Evidência: última atualização há 26 dias (2026-11-25). Recomendação: Forçar atualização das definições e investigar por que ela parou.
- **Backup atrasado** (15 pontos, severidade alta). Evidência: último backup há 16 dias (2026-12-05). Recomendação: Verificar a rotina, corrigir a falha e confirmar uma cópia recente.
- **Usuário com administrador local** (15 pontos, severidade alta). Evidência: conta de uso diário com privilégio de administrador local. Recomendação: Remover o privilégio do uso diário e manter conta administrativa separada e controlada.
- **Disco em nível de alerta** (8 pontos, severidade media). Evidência: uso de disco em 82.0%. Recomendação: Monitorar o crescimento e liberar espaço antes de virar indisponibilidade.

### IMP-FICTICIA-010 — score 42 (Alto)

Sistema: não informado. Setor: Recepção Fictícia. Responsável: não informado.

- **Antivírus não confirmado** (10 pontos, severidade media). Evidência: status 'desconhecido' sem data de atualização. Recomendação: Confirmar presença, estado e data de atualização da proteção.
- **Backup não confirmado** (10 pontos, severidade media). Evidência: status 'desconhecido' sem data do último backup. Recomendação: Confirmar se existe backup e registrar a data da última cópia válida.
- **Equipamento sem responsável** (10 pontos, severidade media). Evidência: campo responsavel vazio. Recomendação: Atribuir um responsável ou registrar o equipamento como compartilhado, com setor dono.
- **Sistema operacional não informado** (8 pontos, severidade media). Evidência: campo sistema_operacional vazio na coleta. Recomendação: Completar a coleta para confirmar se o sistema ainda recebe correções.
- **Uso de disco não informado** (4 pontos, severidade baixa). Evidência: campo disco_uso_percentual vazio na coleta. Recomendação: Completar a coleta de capacidade do disco.

### PC-FICTICIO-002 — score 30 (Alto)

Sistema: Windows 10 Pro. Setor: Financeiro Fictício. Responsável: Pessoa Fictícia 02.

- **Sistema operacional fora de suporte** (30 pontos, severidade critica). Evidência: Windows 10 Pro com suporte encerrado em 2025-10-14. Recomendação: Planejar atualização ou substituição e isolar o equipamento até lá.

### PC-FICTICIO-011 — score 30 (Alto)

Sistema: Windows 11 Pro. Setor: Financeiro Fictício. Responsável: Pessoa Fictícia 11.

- **Backup atrasado** (15 pontos, severidade alta). Evidência: último backup há 11 dias (2026-12-10). Recomendação: Verificar a rotina, corrigir a falha e confirmar uma cópia recente.
- **Disco quase cheio** (15 pontos, severidade alta). Evidência: uso de disco em 91.0%. Recomendação: Liberar espaço, revisar arquivos grandes e planejar ampliação se o uso for legítimo.

### PC-FICTICIO-006 — score 24 (Moderado)

Sistema: Windows 11 Pro. Setor: Atendimento Fictício. Responsável: Pessoa Fictícia 06.

- **Antivírus não confirmado** (10 pontos, severidade media). Evidência: status 'desconhecido' sem data de atualização. Recomendação: Confirmar presença, estado e data de atualização da proteção.
- **Backup não confirmado** (10 pontos, severidade media). Evidência: status 'desconhecido' sem data do último backup. Recomendação: Confirmar se existe backup e registrar a data da última cópia válida.
- **Uso de disco não informado** (4 pontos, severidade baixa). Evidência: campo disco_uso_percentual vazio na coleta. Recomendação: Completar a coleta de capacidade do disco.

### NB-FICTICIO-007 — score 20 (Moderado)

Sistema: Windows 11 Home. Setor: Comercial Fictício. Responsável: Pessoa Fictícia 07.

- **Backup ausente** (20 pontos, severidade alta). Evidência: status informado: ausente. Recomendação: Configurar backup, executar a primeira cópia e testar a restauração.

### NB-FICTICIO-012 — score 15 (Moderado)

Sistema: Windows 11 Pro. Setor: Gestão Fictícia. Responsável: Pessoa Fictícia 12.

- **Usuário com administrador local** (15 pontos, severidade alta). Evidência: conta de uso diário com privilégio de administrador local. Recomendação: Remover o privilégio do uso diário e manter conta administrativa separada e controlada.

### PC-FICTICIO-001 — score 0 (Baixo)

Sistema: Windows 11 Pro. Setor: Administrativo Fictício. Responsável: Pessoa Fictícia 01.

Nenhuma regra disparou para este equipamento.

### PC-FICTICIO-009 — score 0 (Baixo)

Sistema: Windows 11 Pro. Setor: Administrativo Fictício. Responsável: Pessoa Fictícia 09.

Nenhuma regra disparou para este equipamento.

### SRV-FICTICIO-005 — score 0 (Baixo)

Sistema: Ubuntu 22.04 LTS. Setor: Infraestrutura Fictícia. Responsável: Equipe Fictícia de TI.

Nenhuma regra disparou para este equipamento.

## Linhas rejeitadas na importação

- linha 15: data não reconhecida: 'data-errada' (use AAAA-MM-DD ou DD/MM/AAAA)

## Como ler o score

O score é a soma dos pontos das regras que dispararam, limitada a 100. Ele serve para ordenar a fila de correção, não para declarar que um equipamento está seguro. Ausência de achado significa apenas que as regras desta demonstração não encontraram problema nos campos coletados.
