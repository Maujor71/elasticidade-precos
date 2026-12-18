"""Estimadores de elasticidade: OLS ingênuo, efeitos fixos e IV."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.sandbox.regression.gmm import IV2SLS


def _resumo(nome, coef, se, n):
    return {"metodo": nome, "elasticidade": float(coef),
            "ic95_inf": float(coef - 1.96 * se), "ic95_sup": float(coef + 1.96 * se),
            "erro_padrao": float(se), "n": int(n)}


def ols_ingenuo(df):
    X = sm.add_constant(df["log_preco"])
    r = sm.OLS(df["log_quantidade"], X).fit(cov_type="HC1")
    return _resumo("OLS ingênuo (log-log)", r.params.iloc[1], r.bse.iloc[1], r.nobs)


def efeitos_fixos(df):
    dummies = pd.get_dummies(df["produto"], prefix="p", drop_first=True, dtype=float)
    X = pd.concat([df[["log_preco"]].reset_index(drop=True), dummies.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    r = sm.OLS(df["log_quantidade"].values, X).fit(cov_type="cluster",
                                                   cov_kwds={"groups": df["produto"].values})
    return _resumo("OLS com efeito fixo de produto", r.params.iloc[1], r.bse.iloc[1], r.nobs)


def iv_promocao(df):
    dummies = pd.get_dummies(df["produto"], prefix="p", drop_first=True, dtype=float)
    exog = pd.concat([pd.Series(1.0, index=df.index, name="const"),
                      dummies.set_index(df.index)], axis=1)
    modelo = IV2SLS(df["log_quantidade"], exog.join(df[["log_preco"]]),
                    exog.join(df[["promocao"]].astype(float)))
    r = modelo.fit()
    return _resumo("IV: promoção sorteada como instrumento", r.params.iloc[-1], r.bse.iloc[-1], r.nobs)


def primeira_etapa(df):
    """Força do instrumento: efeito da promoção sobre log(preço)."""
    X = sm.add_constant(df["promocao"].astype(float))
    r = sm.OLS(df["log_preco"], X).fit(cov_type="HC1")
    return {"coef_promocao_log_preco": float(r.params.iloc[1]),
            "f_stat": float(r.fvalue), "n": int(r.nobs)}


def cenario_receita(elasticidade, variacao_preco=-0.10, margem=0.35):
    """Efeito aproximado de variar preço sobre receita e lucro unitário total.

    Lucro proporcional a (preço - custo) x quantidade, com custo implícito
    pela margem inicial. Aproximação local; não extrapolar para choques grandes.
    """
    q = (1 + variacao_preco) ** elasticidade
    receita = (1 + variacao_preco) * q
    lucro = ((1 + variacao_preco) - (1 - margem)) / margem * q
    return {"variacao_preco_pct": variacao_preco * 100, "margem_inicial_pct": margem * 100,
            "quantidade_pct": (q - 1) * 100, "receita_pct": (receita - 1) * 100,
            "lucro_pct": (lucro - 1) * 100}
