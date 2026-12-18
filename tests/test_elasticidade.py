import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from estimacao import cenario_receita, efeitos_fixos, iv_promocao, ols_ingenuo  # noqa: E402
from simulacao import ELASTICIDADE_VERDADEIRA, gerar_dados  # noqa: E402


def test_simulacao_reproduzivel():
    a, b = gerar_dados(seed=7), gerar_dados(seed=7)
    assert a.equals(b)
    assert len(a) == 40 * 52


def test_iv_recupera_e_ols_enviesa():
    df = gerar_dados()
    iv, fe = iv_promocao(df), efeitos_fixos(df)
    assert iv["ic95_inf"] <= ELASTICIDADE_VERDADEIRA <= iv["ic95_sup"]
    assert fe["elasticidade"] > ELASTICIDADE_VERDADEIRA + 0.8  # viés forte p/ zero
    assert ols_ingenuo(df)["elasticidade"] > ELASTICIDADE_VERDADEIRA


def test_cenario_receita_sobe_lucro_cai():
    c = cenario_receita(-1.8, variacao_preco=-0.10, margem=0.35)
    assert c["receita_pct"] > 0
    assert c["lucro_pct"] < 0
