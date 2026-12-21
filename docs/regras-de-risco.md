# Regras de risco

Seis regras, cada uma podendo gerar achados com pontos próprios. O score do equipamento é a soma dos pontos, limitada a 100.

## Tabela de pontos

| Código | Achado | Pontos | Severidade |
| --- | --- | ---: | --- |
| SO_FORA_SUPORTE | Sistema operacional fora de suporte | 30 | Crítica |
| ANTIVIRUS_AUSENTE_OU_DESATIVADO | Antivírus ausente ou desativado | 25 | Crítica |
| BACKUP_AUSENTE | Backup ausente | 20 | Alta |
| ANTIVIRUS_DESATUALIZADO | Antivírus sem atualizar há mais de 14 dias | 18 | Alta |
| BACKUP_ATRASADO | Último backup há mais de 7 dias | 15 | Alta |
| USUARIO_ADMIN_LOCAL | Uso diário com administrador local | 15 | Alta |
| DISCO_CHEIO | Disco com 90% ou mais de uso | 15 | Alta |
| ANTIVIRUS_NAO_CONFIRMADO | Antivírus sem confirmação na coleta | 10 | Média |
| BACKUP_NAO_CONFIRMADO | Backup sem confirmação na coleta | 10 | Média |
| SEM_RESPONSAVEL | Equipamento sem responsável | 10 | Média |
| SO_NAO_INFORMADO | Sistema operacional não informado | 8 | Média |
| DISCO_EM_ALERTA | Disco entre 80% e 89,9% de uso | 8 | Média |
| DISCO_NAO_INFORMADO | Uso de disco não informado | 4 | Baixa |

## Faixas de classificação

Score de 0 a 9 é baixo. De 10 a 29, moderado. De 30 a 54, alto. A partir de 55, crítico.

## Como cada regra decide

Sistema fora de suporte. Se o campo `fim_suporte_so` estiver preenchido, ele manda: data anterior à referência dispara o achado, data futura encerra a regra. Sem o campo, vale uma lista curta de sistemas sabidamente sem suporte, como Windows 7, Windows 8.1, Windows Server 2012, Ubuntu 18.04 e Debian 10. Sistema vazio gera o achado de não informado.

Antivírus. Status ausente, desativado, inativo ou desatualizado gera o achado crítico. Com status ativo, a data da última atualização decide: mais de 14 dias gera o achado de desatualizado. Sem status confiável e sem data, gera não confirmado.

Backup. Status ausente, sem backup, desativado ou em falha gera o achado de ausente. Com status válido, último backup há mais de 7 dias gera o achado de atrasado. Sem confirmação nenhuma, gera não confirmado.

Administrador local. O campo booleano verdadeiro dispara o achado. A recomendação é separar conta de uso diário de conta administrativa controlada.

Disco. Uso a partir de 90% é achado alto, entre 80% e 89,9% é alerta, campo vazio é não informado.

Responsável. Campo vazio ou só com espaços dispara o achado. Equipamento compartilhado deve ter setor dono registrado em vez de ficar órfão.

## Leitura correta do score

O score ordena a fila de correção. Ele não mede probabilidade de incidente, não substitui análise de vulnerabilidade e não declara equipamento seguro. Um equipamento com score zero só significa que estas regras não encontraram problema nos campos coletados.

Os pesos refletem uma escolha de priorização: sistema sem correção de segurança e ausência de proteção pesam mais que disco cheio, e incerteza de coleta pesa menos que problema confirmado. Quem for usar em ambiente real deve revisar pesos e prazos com a própria realidade antes de transformar o relatório em meta.
