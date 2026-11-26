"""Gera os 8 comentarios automaticos do Comparativo Mensal a partir do export.

Uso:
    python scripts/validar_comentarios.py data/dados_ficticios_posts.xlsx

O texto impresso aqui deve ser igual ao dos comentarios do Power BI (as medidas
Comentario 1 a 8 da Etapa 4.10). Casas decimais saem com ponto; o Power BI usa a
configuracao regional do Windows.
"""
import sys

import pandas as pd

INICIO, FIM_EXCLUSIVO = "2026-01-01", "2026-10-01"   # janeiro a setembro de 2026
MESES = {1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 5: "Maio", 6: "Junho",
         7: "Julho", 8: "Agosto", 9: "Setembro"}

x = pd.read_excel(sys.argv[1], sheet_name="Export All")
x = x[x["Status"] == "SUCCESS"].copy()
x["Canal"] = x["Channel Type"].replace({"LinkedInCompanyPage": "LinkedIn", "FacebookPage": "Facebook"})
x["Campanha"] = x["Campaign"].fillna("-")
x["Data"] = pd.to_datetime(x["Publish Time"])
x = x.rename(columns={"Total Impressions": "Imp", "Total Interactions": "Int", "Link Clicks": "Clk"})
for c in ["Imp", "Int", "Clk"]:
    x[c] = pd.to_numeric(x[c], errors="coerce").fillna(0)
x = x[x["Imp"] > 0].copy()
x = x[(x["Data"] >= INICIO) & (x["Data"] < FIM_EXCLUSIVO)].copy()   # periodo coberto pelo book
x["Mes"] = x["Data"].dt.month
x["Hora"] = x["Data"].dt.hour

mes = x.groupby("Mes").agg(Int=("Int", "sum"), Imp=("Imp", "sum"), Clk=("Clk", "sum"))
x50 = x[x["Imp"] >= 50].groupby("Mes").agg(Int50=("Int", "sum"), Imp50=("Imp", "sum"))
mes = mes.join(x50).fillna(0)
meses = list(mes.index)
com = []

# 1. Mes com mais interacoes
topo = mes["Int"].max()
m_top = mes["Int"].idxmax()
if m_top != meses[0]:
    ant = mes.loc[m_top - 1, "Int"]
    cresc = round((topo - ant) / ant * 100, 1)
    com.append(f"{MESES[m_top]} registrou o maior volume de interações do período ({topo:,.0f}), "
               f"crescimento de +{cresc}% vs {MESES[m_top - 1]}. Interações incluem curtidas, comentários e "
               f"compartilhamentos — um volume alto indica que o conteúdo publicado neste mês gerou mais "
               f"resposta ativa do público.")
else:
    com.append(f"{MESES[m_top]} foi o mês com mais interações do período ({topo:,.0f}). "
               f"Serve como referência de desempenho para os meses seguintes.")

# 2. Tendencia do Engagement (posts com 50+ impressoes)
eng = (mes["Int50"] / mes["Imp50"]).fillna(0) * 100
eng = eng.round(2)
m_pico, m_vale = eng.idxmax(), eng.idxmin()
if m_pico == meses[-1]:
    com.append(f"O Engagement médio (posts com 50+ impressões) variou de {eng.iloc[0]}% ({MESES[meses[0]]}) a "
               f"{eng.iloc[-1]}% ({MESES[meses[-1]]}), com pico em {MESES[m_pico]}. Tendência positiva — o "
               f"conteúdo está ressoando melhor com o público ao longo do tempo.")
elif m_pico != meses[0]:
    com.append(f"O Engagement médio (posts com 50+ impressões) atingiu seu pico em {MESES[m_pico]} "
               f"({eng[m_pico]}%) e recuou nos meses seguintes, chegando a {eng.iloc[-1]}% em "
               f"{MESES[meses[-1]]}. Esse padrão sugere que houve um período de alta afinidade com os temas "
               f"publicados, seguido de queda — vale analisar o que diferenciou o conteúdo do mês de pico "
               f"para replicar o que funcionou.")
else:
    com.append(f"O Engagement médio variou de {eng.iloc[0]}% ({MESES[meses[0]]}) a {eng.iloc[-1]}% "
               f"({MESES[meses[-1]]}), com pico em {MESES[m_pico]} ({eng[m_pico]}%) e menor índice em "
               f"{MESES[m_vale]} ({eng[m_vale]}%). Quedas de engagement sugerem que o alcance cresceu mais "
               f"rápido do que a capacidade de engajar o público, ou que houve mudança no perfil do "
               f"conteúdo publicado.")

# 3. Canal dominante em Link Clicks
canal = x.groupby("Canal")["Clk"].sum()
total = canal.sum()
c_top = canal.idxmax()
pct = round(canal[c_top] / total * 100)
zeros = ", ".join(sorted(c for c, v in canal.items() if v == 0 and c != c_top))
if pct >= 95:
    com.append(f"{c_top} concentrou {pct}% dos Link Clicks do período — praticamente a totalidade dos cliques. "
               + (f"{zeros} não geraram nenhum clique no período. " if zeros else "")
               + f"Isso indica que o público no {c_top} tem intenção de aprofundamento muito superior "
               f"aos demais canais — priorizar conteúdos com CTA e links diretos no {c_top} é a estratégia "
               f"mais eficiente para gerar cliques.")
else:
    com.append(f"{c_top} concentrou {pct}% dos Link Clicks do período acumulado. Isso reforça que o "
               f"público no {c_top} tem maior intenção de aprofundamento — vale priorizar conteúdos com CTA e "
               f"links diretos neste canal.")

# 4. CTR vs benchmark
ctr = x["Clk"].sum() / x["Imp"].sum()
base = f"O CTR médio do período foi de {ctr * 100:.3f}%, "
if ctr < 0.003:
    com.append(base + "abaixo do benchmark B2B típico (0,3-0,5%). Isso indica oportunidade de melhoria nas "
               "chamadas para ação (CTA) e na relevância dos links utilizados nas publicações — testar "
               "diferentes formatos de CTA pode aumentar a taxa de cliques.")
elif ctr <= 0.005:
    com.append(base + "dentro do benchmark B2B (0,3-0,5%). Resultado positivo — os links e chamadas para ação "
               "estão gerando boa conversão de alcance em cliques.")
else:
    com.append(base + "acima do benchmark B2B (0,3-0,5%). Resultado positivo — os links e chamadas para ação "
               "estão gerando boa conversão de alcance em cliques, indicando que o público tem alta intenção "
               "de aprofundamento.")

# 5. Melhor campanha do periodo
camp = x[x["Campanha"] != "-"].groupby("Campanha")["Clk"].sum()
nome = camp.sort_index()[camp.sort_index() == camp.max()].index[0]
com.append(f'A campanha com mais Link Clicks no período foi "{nome[:80]}" ({camp.max():,.0f} cliques, '
           f'{round(camp.max() / x["Clk"].sum() * 100)}% do total). Conteúdos desta campanha devem ser '
           f'referência para novas produções.')

# 6. Melhor horario
hora = x.groupby("Hora")["Int"].sum()
h = hora[hora == hora.max()].index.min()
periodo = "manhã" if 6 <= h < 12 else ("tarde" if 12 <= h < 18 else "noite")
com.append(f"O horário com mais interações acumuladas no período foi {h:02d}h ({periodo}). Publicar neste "
           f"horário aumenta a probabilidade de o conteúdo ser visto quando o público está mais ativo nas "
           f"plataformas.")

# 7. Interacoes: ultimo mes vs anterior
ult = meses[-1]
if ult - 1 in mes.index:
    v = round((mes.loc[ult, "Int"] - mes.loc[ult - 1, "Int"]) / mes.loc[ult - 1, "Int"] * 100, 1)
    tend, mag = ("alta" if v >= 0 else "queda"), abs(v)
    if mag >= 30:
        com.append(f"Interações em {tend} {'expressiva' if mag >= 50 else 'relevante'} de {mag}% no último mês vs "
                   f"anterior. " + ("Uma queda dessa magnitude merece atenção — vale revisar frequência, temas e "
                                    "formatos publicados no período." if v < 0 else
                                    "Um crescimento dessa magnitude indica forte alinhamento do conteúdo com o "
                                    "público no período."))
    else:
        com.append(f"Interações em {tend} de {mag}% no último mês vs anterior — variação "
                   + ("dentro do esperado para oscilações normais de engajamento." if mag < 15 else
                      "moderada, vale monitorar nos próximos meses."))

    # 8. Link Clicks: ultimo mes vs anterior
    a, p = mes.loc[ult, "Clk"], mes.loc[ult - 1, "Clk"]
    v = round((a - p) / p * 100, 1) if p > 0 else 0
    cm = x[(x["Mes"] == ult) & (x["Campanha"] != "-")].groupby("Campanha")["Clk"].sum()
    if v > 100 and len(cm):
        n8 = cm.sort_index()[cm.sort_index() == cm.max()].index[0]
        com.append(f"Link Clicks em alta expressiva de +{v}% no último mês vs anterior. Atenção: "
                   f"{round(cm.max() / a * 100)}% dos cliques foram gerados pela campanha \"{n8[:55]}\" — a alta "
                   f"não reflete uma tendência geral, mas o desempenho pontual desta campanha específica.")
    else:
        com.append(f"Link Clicks em {'alta' if v >= 0 else 'queda'} de {abs(v)}% no último mês vs anterior.")

for i, t in enumerate(com, 1):
    print(f"{i}. {t}\n")
