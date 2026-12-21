![Inventário e risco de TI, automação em Python com base fictícia](assets/capa.png)

# Inventário e risco de TI

Automação em Python que importa um inventário de equipamentos em CSV ou JSON, normaliza os dados, aplica regras de risco claras e gera um relatório priorizado e explicável em Markdown, HTML ou JSON.

Projeto de portfólio de Bruno Martins Rocha, construído em dezembro de 2026. A base incluída é fictícia, criada para demonstração. Não há cliente, empresa ou equipamento real neste repositório, e o projeto não está em produção.

> English summary: a Python CLI that imports an IT asset inventory from CSV or JSON, normalizes messy fields, applies transparent risk rules (end-of-life OS, outdated antivirus, missing backup, local admin, full disk, missing owner) and produces an explainable, prioritized report in Markdown, HTML or JSON. Built in December 2026 as a portfolio project with clearly fictional sample data. Standard library only, 35 automated tests.

## O problema que ele resolve

Inventário de TI costuma viver numa planilha que ninguém revisa até o problema aparecer. O equipamento com sistema fora de suporte, o antivírus que parou de atualizar e o backup que ninguém confirmou ficam escondidos no meio das linhas.

Esta ferramenta lê essa lista, aponta o que merece atenção primeiro e mostra o motivo de cada ponto do score. Nada de caixa-preta: cada achado traz a evidência encontrada no dado e a correção recomendada.

## O que ele faz

Importa CSV com vírgula ou ponto e vírgula e JSON em lista ou com a chave `ativos`. Aceita nomes de coluna em português e inglês, datas em `AAAA-MM-DD` ou `DD/MM/AAAA`, percentual como `93%`, `82,5` ou fração de planilha, e valores como sim, não, true e false.

Linha inválida não derruba o lote. Ela é rejeitada com o número da linha e o motivo, e aparece no relatório. Equipamento repetido é deduplicado pelo número de série ou pelo hostname, valendo a coleta mais recente.

As regras cobrem sistema operacional fora de suporte, antivírus ausente, desativado, desatualizado ou não confirmado, backup ausente, atrasado ou não confirmado, usuário com administrador local, disco cheio, em alerta ou não informado, e equipamento sem responsável. Campo vazio não vira silêncio: vira achado de incerteza, porque inventário incompleto também é risco.

O score vai de 0 a 100 e é a soma dos pontos das regras que dispararam, com teto de 100. As faixas são baixo até 9, moderado de 10 a 29, alto de 30 a 54 e crítico a partir de 55.

## Resultado na base fictícia

Com a data de referência fixada em 21 de dezembro de 2026, a base fictícia de 12 equipamentos gera score médio de 32,9, com 3 equipamentos em cada faixa de classificação. O relatório completo está em [examples/relatorio-exemplo.md](examples/relatorio-exemplo.md) e em [examples/relatorio-exemplo.html](examples/relatorio-exemplo.html).

Esses números descrevem apenas a base fictícia de demonstração. Não são resultado de cliente nem de ambiente real.

## Demonstração — projeto funcionando

Execução real da CLI sobre a base fictícia: 12 equipamentos analisados, score médio 32.9 de 100, com os mais críticos no topo e o principal achado de cada um.

![Projeto funcionando: relatório com scores de risco](assets/funcionando.png)

## Arquitetura

![Arquitetura: importação, normalização, regras de risco e relatório](assets/arquitetura.png)

O fluxo tem quatro etapas separadas em módulos pequenos. A importação valida formato e tamanho. A normalização padroniza tipos e deduplica. As regras avaliam cada ativo de forma independente e devolvem achados explicáveis. O relatório ordena por prioridade e escapa todo texto vindo do inventário antes de gerar HTML.

Detalhes em [docs/arquitetura.md](docs/arquitetura.md) e as regras completas em [docs/regras-de-risco.md](docs/regras-de-risco.md).

## Como rodar

Requer Python 3.10 ou mais novo. Não há dependência externa para rodar o projeto, só a biblioteca padrão.

```bash
git clone https://github.com/bmrocha/inventario-risco-ti.git
cd inventario-risco-ti

# Relatório em Markdown no terminal, com data fixa para reproduzir o exemplo
PYTHONPATH=src python3 -m inventario_risco analisar data/inventario-ficticio.csv --data-referencia 2026-12-21

# Relatório em HTML gravado em arquivo
PYTHONPATH=src python3 -m inventario_risco analisar data/inventario-ficticio.json --formato html --saida relatorio.html --data-referencia 2026-12-21

# Só validar a importação, sem gerar relatório
PYTHONPATH=src python3 -m inventario_risco validar data/inventario-ficticio.csv

# Listar regras, pontos e faixas
PYTHONPATH=src python3 -m inventario_risco regras
```

Também dá para instalar em modo editável e usar o comando direto:

```bash
python3 -m pip install -e .
inventario-risco analisar data/inventario-ficticio.csv --data-referencia 2026-12-21
```

Sem `--data-referencia`, os prazos de antivírus e backup usam a data de hoje. Fixe a data quando quiser comparar relatórios de coletas diferentes.

## Testes

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

São 35 testes automatizados cobrindo normalização, cada regra de risco, limites de prazo e de disco, importação CSV e JSON, escape de conteúdo no HTML, geração dos três formatos e a CLI.

## Estrutura

```text
inventario-risco-ti/
  assets/            capa, arquitetura e o script que gera as imagens
  data/              base fictícia em CSV e JSON, marcada como fictícia
  docs/              arquitetura, regras, segurança e LGPD, uso e deploy
  examples/          relatório de exemplo gerado da base fictícia
  src/inventario_risco/
    models.py        ativo, achado, resultado e relatório
    loaders.py       importação CSV e JSON com limites
    normalize.py     padronização de campos e deduplicação
    rules.py         regras de risco e score explicável
    report.py        relatório em Markdown, HTML e JSON
    cli.py           comandos analisar, validar e regras
  tests/             testes automatizados
  DESIGN.md          regra visual das imagens e do relatório
```

## Segurança e LGPD

A ferramenta roda local, sem rede, sem coleta automática e sem enviar dado para lugar nenhum. A entrada é tratada como não confiável: limite de 10 MiB e de 50 mil registros, validação de tipos e escape de HTML e Markdown no relatório.

Inventário real pode conter nome de responsável, setor e número de série. Antes de usar com dado de verdade, minimize o que entra, prefira código de setor ou matrícula pseudonimizada no lugar do nome completo, restrinja quem recebe o relatório e defina prazo de retenção. O detalhamento está em [docs/seguranca-lgpd.md](docs/seguranca-lgpd.md).

## Limitações honestas

Isto é uma demonstração de portfólio, não uma plataforma de gestão de ativos nem uma avaliação de segurança. Ele não coleta dado de equipamento nenhum: lê o arquivo que você entregar. Se a coleta estiver errada ou velha, o relatório reflete o erro.

A lista de sistemas fora de suporte é curta e manual. O campo `fim_suporte_so` tem prioridade quando informado, e é o caminho certo para uso real. Os pesos do score são uma escolha de priorização, não uma medida de probabilidade de incidente. Score zero significa apenas que estas regras não encontraram problema nos campos coletados.

Não há autenticação, banco de dados, agendamento nem integração com ferramenta de inventário. Para uso contínuo, o passo seguinte seria alimentar a entrada a partir da fonte oficial de inventário e guardar o histórico para acompanhar a evolução, como descrito em [docs/uso-e-deploy.md](docs/uso-e-deploy.md).

## Autor

Bruno Martins Rocha, especialista sênior de TI e desenvolvedor, de Sete Lagoas, MG. Portfólio em [bmr.sgti.tec.br](https://bmr.sgti.tec.br) e LinkedIn em [linkedin.com/in/brunomartinsrocha](https://www.linkedin.com/in/brunomartinsrocha).

## Licença

MIT. Veja [LICENSE](LICENSE).
