import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

df = pd.read_csv('hr_tratado.csv')
AZUL, CINZA, TXT = '#257de0', '#c2c2c2', '#333333'
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': CINZA, 'axes.labelcolor': TXT, 'xtick.color': TXT, 'ytick.color': TXT})

def barras_h(serie, titulo, arquivo, destaque=1, fmt='{:.0%}', n=None):
    serie = serie.sort_values()
    cores = [CINZA] * (len(serie) - destaque) + [AZUL] * destaque
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(serie) + 1.2))
    ax.barh(serie.index, serie.values, color=cores, height=0.6)
    for i, v in enumerate(serie.values):
        rot = fmt.format(v) + (f'  (n={n[serie.index[i]]})' if n is not None else '')
        ax.text(v, i, ' ' + rot, va='center', color=TXT, fontsize=10)
    ax.set_xticks([]); ax.spines['bottom'].set_visible(False)
    ax.set_title(titulo, loc='left', fontsize=13, color=TXT, pad=12)
    fig.tight_layout(); fig.savefig(f'graficos/{arquivo}', dpi=150); plt.close(fig)

# 1. Turnover por departamento (deptos com 5+ pessoas)
g = df.groupby('Department')['Termd'].agg(['mean', 'count']); g = g[g['count'] >= 5]
barras_h(g['mean'], 'Taxa de turnover por departamento', '01_turnover_departamento.png', destaque=2, n=g['count'])

# 2. Coorte por ano de contratação
c = df.groupby('Ano_Contratacao')['Termd'].agg(['mean', 'count']); c = c[c['count'] >= 5]
fig, ax = plt.subplots(figsize=(8, 4))
cores = [AZUL if a == 2011 else CINZA for a in c.index]
ax.bar(c.index.astype(str), c['mean'], color=cores, width=0.6)
for i, (v, k) in enumerate(zip(c['mean'], c['count'])):
    ax.text(i, v + 0.01, f'{v:.0%}\nn={k}', ha='center', fontsize=9, color=TXT)
ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_ylim(0, 0.9)
ax.set_title('Turnover por ano de contratação: a turma de 2011 perdeu 71%', loc='left', fontsize=13, color=TXT, pad=12)
fig.tight_layout(); fig.savefig('graficos/02_turnover_ano_contratacao.png', dpi=150); plt.close(fig)

# 3. Saída evitável por gestor (Production)
p = df[df['Department'] == 'Production'].copy()
p['ev'] = (p['Categoria_Saida'] == 'Evitável').astype(int)
m = p.groupby('ManagerName')['ev'].agg(['mean', 'count'])
barras_h(m['mean'], 'Production: taxa de saída evitável por gestor', '03_saida_evitavel_gestor.png', destaque=1, n=m['count'])

# 4. Turnover por fonte de recrutamento (10+ contratações)
f = df.groupby('RecruitmentSource')['Termd'].agg(['mean', 'count']); f = f[f['count'] >= 10]
barras_h(f['mean'], 'Taxa de turnover por fonte de recrutamento', '04_turnover_fonte.png', destaque=2, n=f['count'])

# 5. Atrasos x desempenho
d = df.groupby('PerformanceScore')['DaysLateLast30'].mean().reindex(['Exceeds', 'Fully Meets', 'Needs Improvement', 'PIP'])
barras_h(d, 'Média de atrasos nos últimos 30 dias por desempenho', '05_atrasos_desempenho.png', destaque=2, fmt='{:.1f}')
print('ok')
