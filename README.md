# Elasticidade-preço sem se enganar

[![CI](https://github.com/Maujor71/elasticidade-precos/actions/workflows/ci.yml/badge.svg)](https://github.com/Maujor71/elasticidade-precos/actions/workflows/ci.yml)

**Estudo metodológico com dado simulado e rotulado como simulado.** A elasticidade verdadeira é conhecida (−1,8), o preço responde a um choque de demanda não observado e há uma promoção sorteada. A pergunta: qual estimador recupera a elasticidade que uma decisão de preço realmente precisa?

![Estimadores contra a verdade](reports/figura_resumo.png)

## Resultado

| Método | Elasticidade | IC95 |
|---|---:|---:|
| OLS ingênuo (log-log) | −1,20 | −1,27 a −1,13 |
| OLS com efeito fixo de produto | −0,17 | −0,23 a −0,11 |
| IV: promoção sorteada como instrumento | **−1,62** | **−1,94 a −1,31** |
| Verdadeira (processo gerador) | −1,80 | — |

O efeito fixo **piora** o viés: dentro do produto, quase toda variação de preço vem do choque de demanda, e preço alto passa a “prever” demanda alta. Só a variação sorteada da promoção (primeira etapa: −0,166 em log-preço, F = 62,9) identifica a resposta causal — com intervalo largo, como deve ser: identificação honesta custa precisão.

E a decisão não é só elasticidade: cortar preço em 10% com elasticidade −1,8 eleva a receita em 8,8%, mas **reduz o lucro** em 13,7% com margem inicial de 35% (tabela de cenários em `reports/cenarios.csv`). Receita subindo não é argumento para desconto.

## Por que simulação, e não o material original

Os notebooks de elasticidade do curso dependiam de um `df_ready.csv` que não está mais acessível, sem proveniência nem licença comprovadas, e produziam elasticidades de −6 a −68 usando contagem de registros como “demanda”, filtrando produtos por p < 0,05 entre 39 testes e extrapolando faturamento a partir disso. Aquilo não sustenta trabalho publicável. Esta reconstrução prova o método com verdade conhecida em vez de emprestar credibilidade a número implausível.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/reproduzir_analise.py
```

Gera `data/simulado.csv` (2.080 observações: 40 produtos × 52 semanas, semente fixa), tabelas e figura em `reports/`. Testes:

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

## Estrutura

```text
notebooks/01-elasticidade-preco.ipynb   narrativa
src/simulacao.py                        processo gerador conhecido
src/estimacao.py                        OLS, efeitos fixos, IV, cenários
scripts/reproduzir_analise.py           um comando regenera tudo
data/simulado.csv                       gerado pelo script, rotulado
reports/                                estimativas, cenários, figura, resumo
tests/                                  recuperação da verdade e cenários
```

## Limites

Simulação prova método, não mercado: nenhum número aqui descreve produto real. Elasticidade de verdade exige variação exógena de preço (experimento ou instrumento defensável), demanda em unidades vendidas, controles de sazonalidade, concorrência e estoque, e decisão por margem — não por receita. O instrumento aqui é válido por construção; no mundo real, validade do instrumento é a parte difícil e precisa ser argumentada, não assumida.

## Licença

Código e texto: MIT (ver `LICENSE`). O dado é simulado neste repositório e não tem restrição de terceiros.
