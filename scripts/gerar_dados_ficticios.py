"""Gera dados 100% fictícios de redes sociais para o relatório do Power BI.

Os números saem de um gerador aleatório com parâmetros inventados neste script.
Nada aqui deriva de dados reais de qualquer empresa.

Uso (na raiz do projeto):
    python scripts/gerar_dados_ficticios.py

Saídas:
    data/dados_ficticios_posts.xlsx       aba "Export All" (mesmas colunas de um export de publicações)
    data/dados_ficticios_campanhas.xlsx   aba "Campanhas" (colunas Campanha e Tipo)
"""
import numpy as np
import pandas as pd

SEMENTE = 2026
rng = np.random.default_rng(SEMENTE)

INICIO, FIM = "2026-01-01", "2026-09-30"
MESES = pd.period_range("2026-01", "2026-09", freq="M")

# Sazonalidade inventada: multiplicadores por mês (jan..set)
FATOR_ALCANCE = [0.70, 0.80, 1.00, 1.10, 1.20, 1.00, 1.15, 1.30, 1.25]
FATOR_ENGAJ = [0.90, 0.95, 1.20, 1.10, 1.00, 0.85, 1.05, 1.15, 0.95]

# Horários de publicação: pesos por hora
HORAS = np.arange(7, 20)
PESO_HORA = np.array([.03, .10, .14, .14, .11, .06, .05, .09, .10, .08, .05, .03, .02])
PESO_HORA = PESO_HORA / PESO_HORA.sum()
EFEITO_HORA = {h: (1.25 if h in (8, 9, 10) else 1.10 if h in (14, 15, 16) else 0.80 if h >= 18 else 1.0) for h in HORAS}

# Canais: (nome no export, probabilidade de acompanhar a publicação principal,
#          mediana de impressões, dispersão, taxa de engajamento, taxa de clique)
CANAIS = {
    "LinkedInCompanyPage": (1.00, 2100, 0.90, 0.035, 0.0040),
    "FacebookPage":        (0.55, 380, 1.00, 0.020, 0.0015),
    "Instagram":           (0.65, 650, 0.90, 0.050, 0.0),      # a plataforma não informa cliques de link
    "YouTube":             (0.06, 260, 1.00, 0.030, 0.0005),
}

# Campanhas inventadas: (nome, tipo, mês inicial 0-8, duração em meses, qualidade, fator de clique)
CAMPANHAS = [
    ("Guia de Planejamento", "Conteúdo", 0, 2, 1.00, 1.0),
    ("Série Bastidores", "Conteúdo", 0, 3, 0.85, 0.8),
    ("Encontro Anual de Clientes", "Evento/Institucional", 1, 1, 1.30, 0.6),
    ("Webinar Dados na Prática", "Conteúdo", 2, 2, 1.25, 2.8),
    ("Pesquisa de Mercado 2026", "Conteúdo", 2, 3, 1.05, 1.2),
    ("Aniversário da Empresa", "Evento/Institucional", 3, 1, 1.20, 0.5),
    ("Podcast Conversas de Gestão", "Conteúdo", 3, 3, 0.90, 0.9),
    ("Lançamento Plataforma Atlas", "Lançamento", 4, 2, 1.30, 1.6),
    ("Feira Setorial de Inovação", "Evento/Institucional", 4, 1, 1.40, 0.7),
    ("Estudo de Caso Cliente Modelo", "Conteúdo", 5, 2, 1.10, 1.3),
    ("Série Dicas Rápidas", "Conteúdo", 5, 4, 0.80, 0.7),
    ("Whitepaper Eficiência Operacional", "Conteúdo", 6, 2, 1.15, 3.2),
    ("Congresso de Tecnologia", "Evento/Institucional", 6, 1, 1.35, 0.6),
    ("Campanha de Recrutamento", "Institucional", 7, 2, 0.95, 0.5),
    ("Dia do Cliente", "Evento/Institucional", 7, 1, 1.15, 0.5),
    ("Newsletter Mensal", "Conteúdo", 0, 9, 0.75, 0.9),
    ("Semana de Carreiras", "Evento/Institucional", 8, 1, 1.10, 0.5),
    ("Calendário de Conteúdo", "Conteúdo", 8, 1, 1.00, 1.1),
]
PROB_SEM_CAMPANHA = 0.18


def rotulo(c, mes_inicio):
    return f"{MESES[mes_inicio].strftime('%Y%m')} - {c[0]}"


def campanha_ativa(m):
    return [c for c in CAMPANHAS if c[2] <= m < c[2] + c[3]]


linhas = []
dias = pd.bdate_range(INICIO, FIM)
for dia in dias:
    m = (dia.year - 2026) * 12 + dia.month - 1
    for _ in range(rng.poisson(1.05)):
        ativas = campanha_ativa(m)
        camp = None
        if ativas and rng.random() > PROB_SEM_CAMPANHA:
            camp = ativas[rng.integers(len(ativas))]
        hora = int(rng.choice(HORAS, p=PESO_HORA))
        minuto = int(rng.integers(0, 60))
        q = camp[4] * rng.lognormal(0, 0.25) if camp else rng.lognormal(0, 0.25)
        fclique = camp[5] if camp else 1.0
        for canal, (p_acomp, med, disp, eng, ctr) in CANAIS.items():
            if rng.random() > p_acomp:
                continue
            falha = rng.random() < 0.015
            imp = 0 if falha or rng.random() < 0.02 else int(
                rng.lognormal(np.log(med * FATOR_ALCANCE[m]), disp) * q)
            tx_eng = min(eng * FATOR_ENGAJ[m] * EFEITO_HORA[hora] * rng.lognormal(0, 0.35) * (q ** 0.5), 0.35)
            inter = int(round(imp * tx_eng))
            cliques = int(round(min(imp * ctr * fclique * rng.lognormal(0, 0.5), inter))) if ctr > 0 else 0
            shares = int(round(inter * rng.uniform(0.02, 0.10)))
            linhas.append({
                "Status": "FAILED" if falha else "SUCCESS",
                "Channel Type": canal,
                "Publish Time": pd.Timestamp(dia.year, dia.month, dia.day, hora, minuto, 0).strftime("%Y-%m-%d %H:%M:%S"),
                "Campaign": rotulo(camp, camp[2]) if camp else None,
                "Link Clicks": cliques,
                "Total Impressions": imp,
                "Total Shares": shares,
                "Total Interactions": inter,
            })

df = pd.DataFrame(linhas).sort_values("Publish Time").reset_index(drop=True)
with pd.ExcelWriter("data/dados_ficticios_posts.xlsx") as w:
    df.to_excel(w, sheet_name="Export All", index=False)

tipos = pd.DataFrame([{"Campanha": rotulo(c, c[2]), "Tipo": c[1]} for c in CAMPANHAS])
with pd.ExcelWriter("data/dados_ficticios_campanhas.xlsx") as w:
    tipos.to_excel(w, sheet_name="Campanhas", index=False)

print(f"{len(df)} linhas, {df['Campaign'].nunique()} campanhas. Arquivos salvos em data/.")
