"""Simulação rotulada de elasticidade-preço com endogeneidade.

O processo gerador é conhecido de propósito: elasticidade verdadeira -1,8,
choque de demanda que também move o preço (viés do OLS ingênuo) e promoção
sorteada que serve de instrumento. Nada aqui é dado real.
"""
import numpy as np
import pandas as pd

ELASTICIDADE_VERDADEIRA = -1.8


def gerar_dados(n_produtos=40, n_semanas=52, seed=42):
    rng = np.random.default_rng(seed)
    produtos = np.repeat(np.arange(n_produtos), n_semanas)
    semanas = np.tile(np.arange(n_semanas), n_produtos)
    alpha = rng.normal(8.0, 0.5, n_produtos)[produtos]
    preco_base = rng.normal(4.6, 0.4, n_produtos)[produtos]
    sazonalidade = 0.25 * np.sin(2 * np.pi * semanas / 52)
    choque = rng.normal(0, 0.45, len(produtos))          # demanda não observada
    promocao = (rng.random(len(produtos)) < 0.20).astype(int)  # sorteada
    # Preço responde ao choque (endogeneidade) e cai na promoção (instrumento).
    log_preco = preco_base + 0.55 * choque - 0.16 * promocao + rng.normal(0, 0.06, len(produtos))
    log_qtd = (alpha + sazonalidade + ELASTICIDADE_VERDADEIRA * (log_preco - 4.6)
               + choque + rng.normal(0, 0.25, len(produtos)))
    return pd.DataFrame({
        "produto": produtos, "semana": semanas, "promocao": promocao,
        "preco": np.exp(log_preco), "quantidade": np.exp(log_qtd),
        "log_preco": log_preco, "log_quantidade": log_qtd,
    })
