# Arquitetura

Projeto de portfólio construído em dezembro de 2026, com base fictícia de demonstração. Este documento descreve como o código está organizado e por quê.

## Fluxo

```text
arquivo CSV ou JSON
        |
        v
  loaders.py      valida formato, tamanho e quantidade de registros
        |
        v
  normalize.py    padroniza tipos, aceita apelidos de coluna, deduplica
        |
        v
  rules.py        seis regras independentes geram achados explicáveis
        |
        v
  report.py       ordena por prioridade e gera Markdown, HTML ou JSON
        |
        v
  cli.py          comandos analisar, validar e regras
```

Cada etapa recebe dado já validado da anterior. Nenhum módulo faz rede, acessa banco ou depende de biblioteca externa. A biblioteca padrão do Python resolve tudo, o que mantém a instalação trivial e a superfície de risco pequena.

## Módulos

`models.py` guarda as estruturas centrais. `Ativo` é o equipamento normalizado. `Achado` é um risco com código, severidade, pontos, evidência e recomendação. `ResultadoAtivo` soma os pontos com teto de 100 e classifica. `Relatorio` agrega contagens por classificação e por regra.

`loaders.py` lê CSV e JSON. No CSV, detecta o delimitador entre vírgula, ponto e vírgula e tabulação, ignora linhas de comentário começando com `#` e rejeita linha inválida sem derrubar o lote. No JSON, aceita lista direta ou objeto com a chave `ativos` e a marca `dados_ficticios`. Os limites são 10 MiB de arquivo e 50 mil registros.

`normalize.py` é a fronteira de confiança. Converte datas nos dois formatos comuns no Brasil, percentual em texto ou fração, booleanos em português e inglês, limpa espaços, limita tamanho de texto e resolve apelidos de coluna. A deduplicação usa número de série quando existe, senão o hostname, e mantém a coleta mais recente.

`rules.py` concentra as regras. Cada regra é uma função pequena que recebe o ativo e a data de referência e devolve um achado ou nada. Adicionar regra nova é escrever uma função e incluí-la na tupla `REGRAS`, sem tocar no restante.

`report.py` gera os três formatos a partir do mesmo objeto de relatório. Todo texto vindo do inventário passa por escape de HTML e neutralização de barra vertical no Markdown.

`cli.py` expõe `analisar`, `validar` e `regras`, com código de saída 0 para sucesso, 1 para validação com erros e 2 para erro de uso ou de arquivo.

## Decisões

Data de referência explícita. Os prazos de antivírus e backup dependem de uma data. Sem o parâmetro, usa hoje. Com `--data-referencia`, o mesmo arquivo gera sempre o mesmo relatório, o que permite comparar coletas e reproduzir o exemplo publicado.

Incerteza vira achado. Campo vazio de sistema, antivírus, backup ou disco gera achado de não confirmado com pontos menores. Inventário incompleto não pode parecer inventário saudável.

Score somável e auditável. Nada de peso escondido em modelo estatístico. Quem lê o relatório consegue refazer a conta e discordar do peso com argumento, o que é o comportamento certo para priorização de correção.

Sem coleta automática. A ferramenta lê o arquivo entregue. Coletar de equipamento real exigiria credencial, rede e permissão, e mudaria completamente o perfil de risco do projeto. Fica fora do escopo desta demonstração, de propósito.

## Evolução possível

Alimentar a entrada a partir da fonte oficial de inventário em vez de arquivo manual, guardar histórico de scores para mostrar evolução, exportar a fila de correção para a ferramenta de chamados e revisar os pesos com quem opera a fila. Nada disso está implementado aqui, e o README não afirma que esteja.
