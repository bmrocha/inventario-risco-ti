# Design

Regra visual aplicada na capa, no diagrama de arquitetura e no relatório HTML deste projeto.

## Referência

Editorial técnico em papel quente, na linha das capas de repositório bem resolvidas e do Simple Design System do Figma: grade de colunas com fios finos, tipografia forte carregando a hierarquia, muito respiro e um único acento de cor. O elemento visual principal é o relatório real gerado pelo projeto, não ilustração de banco de imagens.

## Paleta

Papel quente `#FAF6EE` como fundo dominante. Tinta quente quase preta `#262019` para texto e fios principais. Um único acento terracota `#B44A2B`, usado no fio de abertura, nos rótulos e nos números das etapas. Vermelho, âmbar e verde aparecem só como cor semântica de score no trecho do relatório. Sem gradiente em nenhum lugar.

## Tipografia

Título em serifada pesada, grande o bastante para continuar legível com a imagem reduzida a 390 px de largura. Corpo em sans neutra. Rótulos curtos em mono caixa alta com tracking, como legenda de página impressa. Nenhum texto essencial abaixo do tamanho que sobrevive à redução para celular.

## Composição

Margens largas e grade editorial de colunas discretas ao fundo. Capa dividida entre título à esquerda e painel do relatório à direita, com cantos retos e fio fino, sem sombra e sem vidro fosco. Arquitetura em quatro caixas numeradas ligadas por seta simples, fechando com faixa de score explicável.

## O que não entra

Robô, cérebro, circuito decorativo, gradiente genérico, pílula ou badge, emoji, ícone genérico de tecnologia, fundo escuro com brilho neon e qualquer número que não venha do relatório real da base fictícia.

## Reprodução

As imagens são geradas por `assets/gerar-imagens.py` com Pillow, a partir das fontes Noto Serif, Noto Sans e DejaVu Sans Mono quando disponíveis no sistema. Rodar o script de novo regenera `assets/capa.png` em 1600 por 900 e `assets/arquitetura.png` em 1600 por 1140. Pillow é dependência só da geração de imagem, não do projeto.

Antes de fechar uma imagem nova, conferir o arquivo aberto em tamanho real e reduzido a 390 px, procurando texto vazando da caixa, corte na borda e sobreposição. Foi assim que a primeira versão foi corrigida: o painel da capa estourou na última linha e as caixas da arquitetura vazaram descrição.
