"""Um comando reproduz a simulação, as estimativas e a figura.

Uso:  python scripts/reproduzir_analise.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from estimacao import cenario_receita, efeitos_fixos, iv_promocao, ols_ingenuo, primeira_etapa  # noqa: E402
from simulacao import ELASTICIDADE_VERDADEIRA, gerar_dados  # noqa: E402


def main():
    df = gerar_dados()
    (ROOT / "data").mkdir(exist_ok=True)
    df.to_csv(ROOT / "data/simulado.csv", index=False)
    reports = ROOT / "reports"; reports.mkdir(exist_ok=True)

    estimativas = pd.DataFrame([ols_ingenuo(df), efeitos_fixos(df), iv_promocao(df)])
    estimativas.to_csv(reports / "estimativas.csv", index=False)
    cenarios = pd.DataFrame([cenario_receita(e, margem=m)
                             for e in [estimativas.iloc[0]["elasticidade"],
                                       estimativas.iloc[2]["elasticidade"],
                                       ELASTICIDADE_VERDADEIRA]
                             for m in [0.20, 0.35, 0.50]])
    cenarios.insert(0, "elasticidade_usada",
                    [estimativas.iloc[0]["elasticidade"]] * 3
                    + [estimativas.iloc[2]["elasticidade"]] * 3
                    + [ELASTICIDADE_VERDADEIRA] * 3)
    cenarios.to_csv(reports / "cenarios.csv", index=False)

    resumo = {"simulado": True, "elasticidade_verdadeira": ELASTICIDADE_VERDADEIRA,
              "n": int(len(df)), "primeira_etapa": primeira_etapa(df),
              "estimativas": estimativas.to_dict("records")}
    (reports / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].scatter(df["log_preco"], df["log_quantidade"], s=6, alpha=0.35)
    axes[0].set_xlabel("log(preço)"); axes[0].set_ylabel("log(quantidade)")
    axes[0].set_title("Dado simulado: preço e demanda se movem juntos")
    y = range(len(estimativas))
    axes[1].errorbar(estimativas["elasticidade"], y,
                     xerr=[estimativas["elasticidade"] - estimativas["ic95_inf"],
                           estimativas["ic95_sup"] - estimativas["elasticidade"]],
                     fmt="o", capsize=4)
    axes[1].axvline(ELASTICIDADE_VERDADEIRA, color="crimson", linestyle="--",
                    label=f"verdadeira ({ELASTICIDADE_VERDADEIRA})")
    axes[1].set_yticks(list(y)); axes[1].set_yticklabels(estimativas["metodo"], fontsize=8)
    axes[1].set_xlabel("Elasticidade estimada (IC95)"); axes[1].legend(fontsize=8)
    axes[1].set_title("Só o IV recupera a elasticidade")
    fig.tight_layout(); fig.savefig(reports / "figura_resumo.png", dpi=150); plt.close(fig)

    print(estimativas.to_string(index=False))
    print("\nPrimeira etapa:", resumo["primeira_etapa"])
    print(f"Tabelas e figura em {reports}")


if __name__ == "__main__":
    main()
