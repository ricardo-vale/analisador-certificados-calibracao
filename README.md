# Analisador Crítico de Certificados de Calibração – Pressão

Ferramenta que faz a **análise crítica do certificado de um padrão de pressão** assim que ele volta da calibração externa, antes de o padrão voltar ao uso.
**A IA lê o certificado; a página faz as contas.** A decisão final é do signatário autorizado.

> **Status:** protótipo validado com 4 certificados fictícios em 13/11/2026 e revalidado em 20/11/2026. **v2 (06/12/2026):** estabilidade entre calibrações consecutivas pelo erro normalizado Eₙ, validada com 13 pares fictícios e com a rodada 4 dos 4 certificados. Ainda não é usado em produção.
> Todos os certificados deste repositório são fictícios (marcados "FICTÍCIO – USO DIDÁTICO").

![Parecer APROVADO do CERT-001, com o cálculo ponto a ponto](docs/img/cert-001-rodada2-aprovado.png)
<!-- VÍDEO: link do vídeo de demonstração (fluxo completo com IA) -->

---

## Problema

Quando um padrão de pressão volta da calibração externa, o laboratório precisa conferir o certificado antes de usá-lo:

- se o documento traz os itens obrigatórios (laboratório, rastreabilidade, incerteza com fator k, condições ambientais etc.);
- se o erro e a incerteza de **cada ponto** estão dentro do critério de aceitação do padrão.

Feita à mão, essa conferência leva **~60 min por certificado** (estimativa de especialista) e é repetitiva: são dezenas de valores lidos, calculados e comparados um a um.

Além do tempo, há risco de **aprovação indevida**: com dezenas de valores e atividades paralelas, um ponto fora do critério pode passar despercebido.

## Solução

Uma página web que recebe o certificado em PDF e devolve um parecer em três níveis:

| Parecer | Quando | Ação |
|---|---|---|
| **APROVADO** | Checklist completo e todos os pontos dentro do critério | Padrão liberado para uso |
| **PENDENTE** | Critérios metrológicos atendidos, mas falta item documental | Solicitar correção ao laboratório |
| **REPROVADO** | Pelo menos um ponto fora do critério | Identificar o padrão como "fora de uso" |

Junto com o parecer, a página mostra o **cálculo ponto a ponto, com unidades**, o checklist documental a)–o) com a evidência de cada item e as observações da IA.

**v2 – estabilidade do padrão:** com o certificado da calibração anterior, a página calcula o erro normalizado Eₙ entre as duas calibrações. |Eₙ| > 1 gera um **alerta de estabilidade**, em campo separado: o parecer APROVADO, PENDENTE ou REPROVADO não muda.

## Como funciona

```
PDF do certificado
      │
      ▼
┌────────────────────────────────┐
│ IA                             │  lê o texto, extrai os dados
│ (extração + checklist)         │  e confere os itens a)–o)
└────────────────────────────────┘
      │  dados estruturados
      ▼
┌────────────────────────────────┐
│ Página (código determinístico) │  calcula |E| e compara E e U
│ (cálculo + regra de decisão)   │  com os limites, ponto a ponto
└────────────────────────────────┘
      │
      ▼
Parecer + cálculo visível  →  signatário confere e decide
```

**Por que a IA não faz os cálculos?** IA é boa para ler documentos com layouts variados; o cálculo de aceitação precisa ser reproduzível e auditável. Cada parte faz o que faz melhor, e a conta fica visível para conferência.

### Checklist documental (núcleo)

| Item | Requisito | Item | Requisito |
|---|---|---|---|
| a) | Título | i) | Data da calibração |
| b) | Laboratório, endereço e local da calibração | j) | Resultados em unidade do SI |
| c) | Nº do certificado em cada página e indicação de fim | k) | Condições ambientais |
| d) | Cliente e endereço | l) | U com fator k **e** nível de confiança |
| e) | Procedimento/norma com revisão | m) | Rastreabilidade (padrão e certificado identificados) |
| f) | Padrões utilizados | n) | Responsável técnico / signatário |
| g) | Descrição e identificação do item | o) | Página X de Y |
| h) | Faixa **e** resolução (classe só para analógico) | | |

Itens condicionais, verificados só quando o certificado declara conformidade: data de emissão e regra de decisão (ABNT NBR ISO/IEC 17025:2017, 7.8.6 – item citado de memória; conferir no exemplar da norma).

### Critérios de aceitação (% do fundo de escala)

| Tipo de padrão | Incerteza (U) | Erro |
|---|---|---|
| Digital de referência | U ≤ 0,02 % | \|E\| ≤ 0,05 % |
| Digital de trabalho | U ≤ 0,1 % | \|E\| ≤ 0,25 % |
| Analógico | U ≤ ½ divisão | erro fiducial = maior \|E\| ÷ faixa × 100 ≤ classe |

- **E = indicação do instrumento − indicação do padrão**, pior caso entre crescente e decrescente.
- **Um ponto fora reprova.** Erro e U são avaliados separadamente.
- A banda de guarda (|E| + U) aparece só como informação, não entra no parecer.
- A correção pela curva não entra no parecer: vai para o orçamento de incerteza das calibrações feitas com o padrão.
- Os critérios vêm da prática de um laboratório acreditado; cada laboratório deve configurar os do seu procedimento.

**Exemplo (CERT-002, padrão digital de trabalho, 0 a 20 MPa, ponto de 20 MPa):**

| Grandeza | Limite | Valor no certificado | Resultado |
|---|---|---|---|
| \|E\| | 0,25 % × 20 MPa = 0,05 MPa | 0,04 MPa | atende |
| U (k = 2) | 0,1 % × 20 MPa = 0,02 MPa | 0,025 MPa | **não atende** |

Um ponto fora → **REPROVADO**.

### Estabilidade entre calibrações (v2)

Eₙ = (E_atual − E_anterior) / √(U_atual² + U_anterior²), ponto a ponto.

| Regra | Como a página aplica |
|---|---|
| Sinal e sentido | E **com sinal**; um Eₙ para crescente × crescente e outro para decrescente × decrescente. Com \|E\| sem sinal, uma inversão de −0,004 para +0,004 MPa daria Eₙ = 0 em vez de 3,77 |
| Alerta | \|Eₙ\| > 1 em qualquer ponto ou sentido. \|Eₙ\| = 1 não alerta (tolerância só para o erro numérico do computador) |
| Ajuste | "Como deixado" do anterior × "como encontrado" do atual. O parecer usa o "como deixado"; "como encontrado" fora do limite gera aviso separado. Ajuste sem tabelas separadas: não calcula. Ajuste não informado: calcula, com aviso |
| Mesmo item | Mesmo número de série e data anterior antes da atual; senão, não calcula |
| Pontos comuns | Mesma indicação e mesma unidade, sem interpolar nem converter; os excluídos são listados. Sem ponto comum: "não avaliado", nunca "sem alerta" |
| k e nível de confiança | Mesmo k em cada ponto e mesmo nível de confiança; se divergir ou faltar, não calcula |

**Limitações do Eₙ:** mede a compatibilidade entre duas calibrações, não a taxa de deriva no tempo; incertezas grandes tornam o critério permissivo; supõe calibrações independentes (com correlação positiva, como mesmo laboratório e mesmo padrão, fica mais permissivo). É uma adaptação do Eₙ de ensaios de proficiência (ISO/IEC 17043 e ISO 13528, citadas de memória).

## Como testar

**Ferramenta:** https://claude.ai/artifact/EHDjdLnvDGzpPvsVujJkfF

1. **Sem IA (qualquer pessoa):** na seção "2. Ou abrir um exemplo", clique em um dos 4 certificados. Os dados já estão extraídos e o parecer aparece na hora.
2. **Com IA (exige conta no Claude):** na seção "1. Analisar um certificado com IA", envie um dos PDFs da pasta `certificados/` e clique em "Analisar com IA".

| Exemplo | Tipo e faixa | Erro plantado | Parecer esperado |
|---|---|---|---|
| CERT-001 | Digital de referência, 0–10 MPa | Nenhum | APROVADO |
| CERT-002 | Digital de trabalho, 0–20 MPa | U = 0,025 MPa > 0,02 MPa em 1 ponto | REPROVADO |
| CERT-003 | Analógico, 0–1600 kPa | Faltam k) e l) | PENDENTE |
| CERT-004 | Digital de referência, 0–2000 kPa | \|E\| = 1,1 kPa > 1,0 kPa; faltam f), m), o) | REPROVADO |

O gabarito completo está em `testes/gabarito.csv`.

**Estabilidade (v2):** na seção "3. Histórico do padrão", os botões P1 a P10 abrem 13 pares fictícios já extraídos (sem IA). Com IA, envie `certificados/pares/Pn_anterior.pdf` na seção 3 e `Pn_atual.pdf` na seção 1. Gabarito em `testes/gabarito_deriva.csv`.

| Resultado esperado | Pares |
|---|---|
| Alerta de estabilidade | P2 (mudança em 6 MPa), P3 (inversão de sinal), P4 (ajuste; "como encontrado" fora em 8 MPa), P9 (\|Eₙ\| = 1,000 sem alerta e 1,100 com alerta) |
| Sem alerta | P1 (estável), P6a (k divergente ou ausente em 2 pontos, não calculados), P7a (só 1 ponto comum), P10 (ajuste não informado, com aviso) |
| Não avaliado | P5 (ajuste sem separar tabelas), P6b (nível 95 % × 95,45 %), P7b (kPa × MPa), P8a (série diferente), P8b (datas invertidas) |

## Resultados

Teste com os 4 certificados fictícios e gabarito. Rodada 1 em 13/11/2026; rodada 2 em 13/11 (CERT-001 e 002) e 20/11/2026 (CERT-003 e 004); rodada 3 em 20/11/2026.

| Certificado | Esperado | Rodada 1 | Rodada 2 (após correção do item h) | Rodada 3 (após correção do item c) |
|---|---|---|---|---|
| CERT-001 | APROVADO | PENDENTE (falso positivo em h) | APROVADO | **APROVADO** |
| CERT-002 | REPROVADO | REPROVADO (+ falso positivo em h) | REPROVADO | **REPROVADO** |
| CERT-003 | PENDENTE | PENDENTE | PENDENTE | **PENDENTE** |
| CERT-004 | REPROVADO | REPROVADO | REPROVADO (+ falso positivo em c) | **REPROVADO** |

Na rodada 3, os 4 pareceres e os 4 checklists a)–o) bateram com o gabarito, sem falso positivo.

**CERT-001, rodada 1:** PENDENTE por falso positivo no item h). Na rodada 2, após a correção, saiu APROVADO (tela no início deste README).

![CERT-001 na rodada 1: PENDENTE por falso positivo no item h)](docs/img/cert-001-rodada1-pendente.png)

**CERT-002, rodada 2:** REPROVADO; U = 0,025 MPa no ponto de 20 MPa, acima do limite de 0,02 MPa.

![CERT-002 na rodada 2: REPROVADO por U fora do critério em 20 MPa](docs/img/cert-002-rodada2-reprovado.png)

**CERT-003:** checklist com k) e l) ausentes e as observações da IA.

![CERT-003: checklist com os itens k) e l) ausentes e observações da IA](docs/img/cert-003-checklist.png)

**CERT-004:** REPROVADO; |E| = 1,1 kPa no ponto de 1500 kPa, acima do limite de 1 kPa, e itens f), m) e o) ausentes.

![CERT-004: REPROVADO por erro fora do critério e três itens documentais ausentes](docs/img/cert-004-reprovado.png)

**Rodada 4 – v2 (06/12/2026):** a instrução da IA ganhou campos novos (série, data, nível de confiança, ajuste e tabela "como encontrado"), então o teste foi repetido. Os 4 pareceres e os 4 checklists a)–o) bateram com o gabarito. Nos pares com IA (P3, P4, P5, P6b, P8b e P10), os 6 resultados bateram com o gabarito de estabilidade. O cálculo da página, sem IA, foi conferido por script contra os dois gabaritos: 129 de 129 verificações (`testes/test_deriva.js`); o mesmo script acusa 7 falhas se o Eₙ for calculado com \|E\| sem sinal ou sem a tolerância.

**P4 com IA na ferramenta pública (16/12/2026):** par com ajuste. O parecer usa o "como deixado" e sai APROVADO; o "como encontrado" fora do limite em 8 MPa gera um aviso separado, que não altera o parecer. O print mostra 9 s de IA, acima da faixa medida na rodada 4 (5,7 a 7,9 s); os números registrados não mudam.

![P4 na v2: parecer APROVADO pelo "como deixado", com aviso de "como encontrado" fora do limite em 8 MPa](docs/img/p4-v2-aprovado-aviso-como-encontrado.png)

**P4, estabilidade:** "como deixado" anterior contra "como encontrado" atual. Em 8 MPa, Eₙ = (0,007 − 0,001) MPa ÷ √(0,0015² + 0,0015²) MPa = 0,006 MPa ÷ 0,002121 MPa = 2,828 no crescente e (0,0065 − 0,001) MPa ÷ 0,002121 MPa = 2,593 no decrescente, acima de 1: alerta de estabilidade. Nos demais pontos, Eₙ = 0,094 (compatível). Nenhum ponto excluído; o alerta fica separado do parecer, que continua APROVADO.

![P4 na v2: tabela do Eₙ com alerta de estabilidade em 8 MPa (2,828 e 2,593)](docs/img/p4-v2-alerta-estabilidade-en.png)

| Métrica | Valor | Origem |
|---|---|---|
| Erros plantados detectados | 7 de 7 | Medido (teste com gabarito, 13 e 20/11/2026) |
| Pareceres corretos | 4 de 4 (após a correção do item h); na rodada 3, também os 4 checklists iguais ao gabarito, após a correção do item c) | Medido (teste com gabarito, 13 e 20/11/2026) |
| Tempo da IA | ~7 s por certificado (6,0 a 7,3 s medidos); na v2, 5,7 a 7,9 s | Medido (13/11 a 06/12/2026) |
| Conferência humana do parecer | ~1 min por certificado | Medido (13/11/2026) |
| Análise manual de referência | ~60 min por certificado | **Estimativa de especialista** (não medido) |

**O que os testes ensinaram**

- **Falso positivo no item h) (rodada 1 do CERT-001 e 002):** a instrução do item h) cobrava classe de exatidão também de instrumento digital. Foi corrigida para exigir faixa e resolução, com classe só para analógico. Depois da correção, o teste foi repetido e comparado com o gabarito.
- **Ajuste no dado de teste:** o CERT-002 imprimia U com 2 casas (0,03 em vez de 0,025). Corrigido para 3 casas.
- **Ganho não previsto:** no CERT-003, a IA apontou sozinha a histerese de até 4 kPa e a falta da data de calibração do padrão.
- **Falso positivo no item c) (rodada 2 do CERT-004):** a IA leu "identificação em cada página" como numeração de página, que é o item o), e contou a mesma falta duas vezes. A instrução foi corrigida: o item c) cobra o número do certificado em cada página e a indicação de fim; a numeração de página (x de y) é avaliada só no item o). Depois da correção, o teste foi repetido com os 4 certificados (rodada 3).
- **Erro de operação pego pela regra (rodada 4):** num par, o certificado atual de outro par foi carregado por engano. A página não comparou, por "número de série diferente", em vez de dar um resultado falso.
- **Lição:** a instrução para a IA precisa ser tão específica quanto um procedimento técnico. Os dois falsos positivos vieram de termos ambíguos, e cada correção exigiu repetir o teste completo.

## Como foi construído com IA

Primeira versão construída em 1 dia com o Claude, sem escrever código à mão:

1. **Critérios:** defini o checklist a)–o) e os limites de aceitação a partir da minha prática como signatário autorizado.
2. **Dados de teste:** pedi ao Claude certificados fictícios com erros plantados e um gabarito, para medir os acertos de forma objetiva.
3. **Ferramenta:** a página foi gerada pelo Claude e usa a IA dentro dela para ler o PDF; os cálculos ficam em código determinístico.
4. **Teste e correção:** rodei os 4 certificados, comparei com o gabarito, encontrei dois falsos positivos (itens h) e c)), corrigi a instrução da IA a cada vez e repeti o teste.
5. **Organização:** Projeto no Claude com instruções, arquivos de teste e diário de bordo, para qualquer nova conversa continuar do mesmo ponto.

## Limitações

- **Amostra pequena e fictícia:** 4 casos de teste provam o método, não o uso em produção.
- **Tempos:** os ~60 min são estimativa de especialista; o ~1 min e os tempos da IA foram medidos.
- **PDF com texto:** certificado digitalizado (imagem) ainda não é lido.
- **Acesso:** a análise com IA pelo link exige conta no Claude; os exemplos funcionam sem IA.
- **Decisão humana:** a ferramenta prepara o parecer; quem decide e assina é o signatário autorizado.
- **Critérios configuráveis:** vêm do procedimento de um laboratório; outro laboratório deve usar os seus.
- **Norma:** os itens da ABNT NBR ISO/IEC 17025:2017 foram citados de memória; conferir no exemplar da norma.

**Para uso em produção falta:** validação como software (17025:2017, 7.11.2 – citado de memória), amostra real anonimizada comparada com o parecer do signatário (meta: zero falso negativo), variedade de formatos (psi, bar, MPa; layouts diferentes), leitura de PDF digitalizado, controle de versão das regras e autorização para enviar certificados a um serviço de IA externo.

## Próximas versões

- ~~Histórico do padrão (v2)~~: **feito em 06/12/2026** (alerta de estabilidade pelo Eₙ).
- **Taxa de deriva e curva de regressão** com várias calibrações, hoje feitas em planilha separada (o Eₙ compara só duas calibrações consecutivas).
- **Leitura de PDF digitalizado** (OCR ou IA com visão).
- **Outras grandezas:** temperatura e massa.
- **Automação:** certificado chega por e-mail, é analisado e o resultado vai para a planilha de controle.

## Estrutura do repositório

```
analisador-certificados-calibracao/
├── README.md
├── analisador_pagina.html          # página: interface, cálculo e regra de decisão
├── gerar_certificados_ficticios.py # gera os 4 PDFs de teste com erros plantados
├── gerar_pares_deriva.py           # v2: gera os 13 pares, os dados extraídos e o gabarito de estabilidade
├── certificados/                   # certificados fictícios de teste
│   ├── CERT-001_ref_0-10MPa.pdf
│   ├── CERT-002_trab_0-20MPa.pdf
│   ├── CERT-003_analog_0-1600kPa.pdf
│   ├── CERT-004_ref_0-2000kPa.pdf
│   └── pares/                      # v2: 26 PDFs (Pn_anterior e Pn_atual)
├── testes/
│   ├── gabarito.csv                # parecer e erros esperados por certificado
│   ├── gabarito_deriva.csv         # v2: resultado esperado de estabilidade por par
│   ├── pares_deriva.json           # v2: dados dos pares, já extraídos
│   └── test_deriva.js              # v2: confere o cálculo da página contra os gabaritos (node)
└── docs/
    └── img/                        # prints usados neste README
```

## Autor

**Ricardo Vale de Farias** – Técnico em Metrologia com mais de 20 anos em calibração e qualidade laboratorial (ABNT NBR ISO/IEC 17025), especialidade Pressão. Atuou como Signatário Autorizado, elaborando procedimentos e emitindo e analisando criticamente certificados. Concluindo Engenharia de Software.

[LinkedIn: linkedin.com/in/ricardovale-metrologia](https://www.linkedin.com/in/ricardovale-metrologia)

Projeto desenvolvido com apoio do Claude (IA) para a programação. O domínio técnico, os critérios e a validação dos resultados são do autor.
