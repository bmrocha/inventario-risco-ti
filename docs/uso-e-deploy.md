# Uso e deploy

## Requisitos

Python 3.10 ou mais novo. Nenhuma dependência externa para rodar a análise. Pillow só é necessário para regenerar as imagens em `assets/`.

## Uso direto, sem instalar

```bash
PYTHONPATH=src python3 -m inventario_risco analisar data/inventario-ficticio.csv --data-referencia 2026-12-21
PYTHONPATH=src python3 -m inventario_risco analisar data/inventario-ficticio.json --formato html --saida relatorio.html
PYTHONPATH=src python3 -m inventario_risco analisar data/inventario-ficticio.csv --formato json --saida relatorio.json
PYTHONPATH=src python3 -m inventario_risco validar data/inventario-ficticio.csv
PYTHONPATH=src python3 -m inventario_risco regras
```

## Instalação local

```bash
python3 -m pip install -e .
inventario-risco analisar data/inventario-ficticio.csv --data-referencia 2026-12-21
```

## Formato de entrada

CSV com vírgula ou ponto e vírgula, ou JSON em lista ou objeto com a chave `ativos`. Colunas aceitas, com apelidos em inglês entre parênteses:

```text
hostname (computer_name)            obrigatório
tipo (type)
sistema_operacional (os)
fim_suporte_so (os_support_end)     AAAA-MM-DD ou DD/MM/AAAA
antivirus_status
antivirus_atualizado_em
backup_status
ultimo_backup_em
usuario_admin_local (local_admin)   sim, não, true, false, 1, 0
disco_uso_percentual                93, 93%, 82,5 ou 0.93
responsavel (owner)
setor (department)
numero_serie (serial_number)
coletado_em (collected_at)
```

Status reconhecidos para antivírus e backup incluem ativo, ok, configurado e sucesso como válidos, e ausente, desativado, inativo, falha e erro como problema. Valor desconhecido sem data vira achado de não confirmado, em vez de ser ignorado em silêncio.

## Códigos de saída

Zero para sucesso. Um quando o comando `validar` encontra linha inválida. Dois para arquivo inexistente, formato não suportado ou outro erro de uso. Isso permite encaixar a validação num script de rotina sem interpretar texto.

## Rotina sugerida para uso real

Exportar o inventário da fonte oficial, rodar `validar` e corrigir a coleta antes de analisar. Gerar o relatório com data de referência fixa da coleta. Distribuir só para quem corrige, respeitando o cuidado com dado pessoal descrito em [seguranca-lgpd.md](seguranca-lgpd.md). Guardar o JSON de cada rodada para comparar a evolução do score médio e dos achados repetidos.

Agendamento pode ser feito com o agendador do próprio sistema operacional chamando a CLI. Este projeto não traz serviço, daemon nem painel web, e não deve ser exposto como aplicação pública sem uma camada própria de autenticação e controle de acesso, que não existe aqui.

## Testes e imagens

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 assets/gerar-imagens.py
```

Os testes são 35 e rodam em menos de um segundo. O script de imagens regenera capa e arquitetura seguindo a regra visual de [../DESIGN.md](../DESIGN.md).
