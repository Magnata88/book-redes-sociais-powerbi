"""Calcula os KPIs mensais do book direto do export, para conferir o Power BI.

Uso:
    python scripts/validar_kpis.py "data/dados_ficticios_posts.xlsx"
"""
import sys

import pandas as pd

df = pd.read_excel(sys.argv[1], sheet_name="Export All")
df = df[df["Status"] == "SUCCESS"].copy()
df["DataHora"] = pd.to_datetime(df["Publish Time"])
df = df[(df["DataHora"] >= "2026-01-01") & (df["Total Impressions"] > 0)]
df["Mes"] = df["DataHora"].dt.to_period("M")


def resumo(g):
    g50 = g[g["Total Impressions"] >= 50]
    imp = g["Total Impressions"].sum()
    return pd.Series({
        "Posts c/ campanha": g["Campaign"].notna().sum(),
        "Impressoes": imp,
        "Interacoes": g["Total Interactions"].sum(),
        "Link Clicks": g["Link Clicks"].sum(),
        "Shares": g["Total Shares"].sum(),
        "Eng %": 100 * g["Total Interactions"].sum() / imp,
        "CTR %": 100 * g["Link Clicks"].sum() / imp,
        "Posts 50+ imp": len(g50),
        "Eng % 50+ imp": 100 * g50["Total Interactions"].sum() / g50["Total Impressions"].sum(),
    })


print(df.groupby("Mes").apply(resumo).round(3).to_string())
