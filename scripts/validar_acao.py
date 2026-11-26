"""Calcula a Acao (Escalar/Patrocinar/Manter/Revisar/Descontinuar/Evento) de cada post.

Uso:
    python scripts/validar_acao.py data/dados_ficticios_posts.xlsx data/dados_ficticios_campanhas.xlsx

Serve para conferir a pagina "Performance dos Conteudos" do Power BI: a contagem por mes
e por acao impressa aqui deve ser igual a da matriz do relatorio.

Regra (a mesma do book):
- So entram posts com 50+ impressoes.
- Campanhas do tipo Evento/Institucional/Data comemorativa recebem o rotulo
  "Evento/Institucional" e nao entram no benchmark.
- Benchmark por canal = Eng.% e CTR% historicos (meses anteriores), media +/- 0,5 desvio padrao.
  CTR so considera posts com link clicks > 0.
- Post com link: alto Eng + alto CTR = Escalar; alto Eng = Patrocinar;
  baixo Eng + alto CTR = Revisar; baixo Eng + baixo CTR = Descontinuar; resto = Manter.
- Post sem link: alto Eng = Escalar; baixo Eng = Revisar; resto = Manter.
- Sem historico (1o mes ou canal novo): compara com a media do mes, sem zona neutra.
"""
import sys

import pandas as pd

MULT_DP = 0.5
MIN_IMP = 50
TIPOS_EXCLUIDOS = {"Evento/Institucional", "Evento", "Institucional", "Data comemorativa"}
ORDEM = ["Escalar", "Patrocinar", "Manter", "Revisar", "Descontinuar", "Evento/Institucional"]
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set"]

posts_xlsx, tipos_xlsx = sys.argv[1], sys.argv[2]
x = pd.read_excel(posts_xlsx, sheet_name="Export All")
x = x[x["Status"] == "SUCCESS"].copy()
x["Canal"] = x["Channel Type"].replace({"LinkedInCompanyPage": "LinkedIn", "FacebookPage": "Facebook"})
x["Campanha"] = x["Campaign"].fillna("-")
x["Data"] = pd.to_datetime(x["Publish Time"])
for c in ["Total Impressions", "Total Interactions", "Link Clicks"]:
    x[c] = pd.to_numeric(x[c], errors="coerce").fillna(0)
x = x[x["Total Impressions"] > 0].copy()
x["Mes"] = x["Data"].dt.month
x["Eng"] = x["Total Interactions"] / x["Total Impressions"] * 100
x["CTR"] = x["Link Clicks"] / x["Total Impressions"] * 100
x = x[x["Total Impressions"] >= MIN_IMP]

tipos = pd.read_excel(tipos_xlsx)
excluidas = set(tipos.loc[tipos["Tipo"].isin(TIPOS_EXCLUIDOS), "Campanha"])
x["Evento"] = x["Campanha"].isin(excluidas)


def classificar(r, ref, m_eng, m_ctr):
    if r["Evento"]:
        return "Evento/Institucional"
    tem_link = r["Link Clicks"] > 0 or r["CTR"] > 0
    k = ref.get(r["Canal"])
    if k is None:                                   # sem historico: media do mes
        if tem_link:
            if r["Eng"] >= m_eng and r["CTR"] >= m_ctr:
                return "Escalar"
            if r["Eng"] >= m_eng:
                return "Patrocinar"
            return "Revisar" if r["CTR"] >= m_ctr else "Descontinuar"
        return "Escalar" if r["Eng"] >= m_eng else "Revisar"
    te, tc = k["dp_eng"] * MULT_DP, k["dp_ctr"] * MULT_DP
    alto_e, baixo_e = r["Eng"] > k["eng"] + te, r["Eng"] < k["eng"] - te
    if tem_link:
        alto_c, baixo_c = r["CTR"] > k["ctr"] + tc, r["CTR"] < k["ctr"] - tc
        if alto_e and alto_c:
            return "Escalar"
        if alto_e:
            return "Patrocinar"
        if baixo_e and alto_c:
            return "Revisar"
        if baixo_e and baixo_c:
            return "Descontinuar"
        return "Manter"
    return "Escalar" if alto_e else ("Revisar" if baixo_e else "Manter")


resultado, historico = [], pd.DataFrame()
for m in range(1, 10):
    mes = x[x["Mes"] == m].copy()
    base = mes[~mes["Evento"]]
    ref = {}
    for canal, d in historico.groupby("Canal") if len(historico) else []:
        dl = d[d["Link Clicks"] > 0]
        ref[canal] = {
            "eng": d["Eng"].mean(), "dp_eng": d["Eng"].std() if len(d) > 1 else 0,
            "ctr": dl["CTR"].mean() if len(dl) else 0, "dp_ctr": dl["CTR"].std() if len(dl) > 1 else 0,
        }
    m_eng = base["Eng"].mean() if len(base) else 0
    bl = base[base["Link Clicks"] > 0]
    m_ctr = bl["CTR"].mean() if len(bl) else 0
    mes["Acao"] = [classificar(r, ref, m_eng, m_ctr) for _, r in mes.iterrows()]
    resultado.append(mes)
    historico = pd.concat([historico, base], ignore_index=True)

r = pd.concat(resultado)
tab = pd.crosstab(r["Mes"], r["Acao"]).reindex(columns=ORDEM, fill_value=0)
tab.index = [MESES[i - 1] for i in tab.index]
tab["Total"] = tab.sum(axis=1)
print(tab.to_string())
