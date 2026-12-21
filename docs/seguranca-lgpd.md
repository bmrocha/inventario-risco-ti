# Segurança e LGPD

Este projeto é uma demonstração de portfólio com dados fictícios. Mesmo assim, ele foi escrito como se fosse receber inventário de verdade, porque é esse o uso que o desenho sugere.

## Postura da ferramenta

Execução local, sem rede, sem telemetria e sem envio de dado para serviço externo. Sem coleta automática em equipamento nenhum: a entrada é o arquivo que o operador entrega. Sem dependência externa em tempo de execução, o que elimina risco de pacote comprometido na cadeia de instalação.

## Entrada não confiável

Arquivo de inventário pode vir de exportação de terceiros e deve ser tratado como entrada hostil até prova em contrário.

O tamanho é limitado a 10 MiB e a quantidade a 50 mil registros, para um arquivo absurdo não travar a máquina. Tipos são validados campo a campo, com erro por linha em vez de falha geral. Texto tem tamanho limitado. Nenhum conteúdo do arquivo é executado, avaliado como código ou usado como caminho de saída.

No relatório HTML, todo texto vindo do inventário é escapado, então um hostname com marcação maliciosa aparece como texto, não como script. No Markdown, a barra vertical é neutralizada para não quebrar a tabela. Há teste automatizado cobrindo o escape de HTML.

## Dados pessoais e LGPD

Inventário de TI frequentemente contém dado pessoal: nome do responsável, setor, número de série vinculado a uma pessoa e, em coletas descuidadas, até usuário de rede. Nome de responsável é dado pessoal comum e entra no escopo da LGPD quando o inventário é de uma organização real.

Antes de usar com dado real, vale aplicar o básico bem feito. Coletar só o campo necessário para a finalidade de priorizar correção. Preferir matrícula pseudonimizada ou código de setor no lugar do nome completo quando o relatório circular. Restringir o acesso ao relatório a quem corrige o problema. Definir prazo de retenção e apagar relatório velho. Não publicar relatório com nome de pessoa em repositório, chamado público ou grupo aberto.

A base incluída neste repositório é fictícia e marcada como fictícia no arquivo, no relatório gerado e na capa. Nomes como Pessoa Fictícia 01, setores fictícios e séries começando com FICT não correspondem a pessoa ou equipamento real.

## O que a ferramenta não faz

Não faz varredura de rede, não testa vulnerabilidade, não acessa equipamento com credencial e não altera configuração nenhuma. Qualquer evolução nessa direção exigiria autorização formal do dono do ambiente, escopo escrito e registro de execução, e está fora deste projeto.

## Limitações

O relatório herda a qualidade da coleta. Data errada gera achado errado. A lista de sistemas fora de suporte é curta e manual, e o campo de fim de suporte é a fonte confiável. Os pesos do score são escolha de priorização documentada em [regras-de-risco.md](regras-de-risco.md), não medida de risco absoluto.
