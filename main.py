import pandas as pd

# =========================================
# 1. CARREGAR
# =========================================
df = pd.read_csv("HRDataset_v14.csv")
print(df.shape)

# =========================================
# 2. DIAGNÓSTICO (antes da limpeza)
# =========================================
df.info()
print(df.isnull().sum())
print(df["Department"].unique())

# Quem são os ManagerID vazios?
print(df[df["ManagerID"].isnull()]["ManagerName"].value_counts())

# =========================================
# 3. LIMPEZA
# =========================================
# 3.1 Tirar espaços do Department
df["Department"] = df["Department"].str.strip()

# 3.1b Tirar espaços do Position ("Data Analyst " aparecia duplicado)
df["Position"] = df["Position"].str.strip()
df["Sex"] = df["Sex"].str.strip()
df["Employee_Name"] = df["Employee_Name"].str.strip()

# 3.2 Converter datas
df["DOB"] = pd.to_datetime(df["DOB"])
df["DateofHire"] = pd.to_datetime(df["DateofHire"])
df["DateofTermination"] = pd.to_datetime(df["DateofTermination"])
df["LastPerformanceReview_Date"] = pd.to_datetime(df["LastPerformanceReview_Date"])

# 3.3 Corrigir DOB no futuro (ano com 2 dígitos virou 20xx)
futuro = df['DOB'] > pd.Timestamp.today()
df.loc[futuro, 'DOB'] = df.loc[futuro, 'DOB'] - pd.DateOffset(years=100)

# 3.4 Preencher ManagerID do Webster Butler
df["ManagerID"] = df["ManagerID"].fillna(39)

# =========================================
# 4. CONFERÊNCIA (depois da limpeza)
# =========================================
df.info()
print(df["Department"].unique())
print(df["DOB"].min(), df["DOB"].max())

# =========================================
# 5. ANÁLISE — Turnover
# =========================================
# 5.1 Taxa geral
print(df['Termd'].mean())

# 5.2 Taxa por departamento (maior → menor)
print(df.groupby('Department')['Termd'].mean().sort_values(ascending=False))

print(df['Department'].value_counts())

print(df[(df['Department'] == 'Production') & (df['Termd'] == 1)]['TermReason'].value_counts())

# =========================================
# 6. CATEGORIZAR MOTIVOS DE SAÍDA
# =========================================
categorias = {
    # Evitável
    'Another position': 'Evitável',
    'unhappy': 'Evitável',
    'more money': 'Evitável',
    'hours': 'Evitável',

    # Não evitável
    'retiring': 'Não evitável',
    'career change': 'Não evitável',
    'return to school': 'Não evitável',
    'relocation out of area': 'Não evitável',
    'military': 'Não evitável',
    'maternity leave - did not return': 'Não evitável',
    'medical issues': 'Não evitável',


    # Demissão
    'attendance': 'Demissão',
    'performance': 'Demissão',
    'no-call, no-show': 'Demissão',
    'gross misconduct': 'Demissão',
    
}

df['Categoria_Saida'] = df['TermReason'].map(categorias)

# Conferência: Production, só quem saiu
prod_saiu = df[(df['Department'] == 'Production') & (df['Termd'] == 1)]
print(prod_saiu['Categoria_Saida'].value_counts(dropna=False))

# =========================================
# 7. COMPARAR QUEM FICOU x QUEM SAIU (EVITÁVEL) — PRODUCTION
# =========================================
# 1. Filtrar só a Production
prod = df[df['Department'] == 'Production'].copy()

# 2. Criar a coluna Grupo vazia
prod['Grupo'] = None

# Quem ainda trabalha lá
prod.loc[prod['Termd'] == 0, 'Grupo'] = 'Ficou'

# Quem saiu por motivo evitável (usa a coluna da Missão 5)
prod.loc[prod['Categoria_Saida'] == 'Evitável', 'Grupo'] = 'Saiu (evitável)'

# 3. Tirar quem não entrou em nenhum grupo (não evitável e demissão)
prod = prod.dropna(subset=['Grupo'])

# 4. Comparar as médias
resultado = prod.groupby('Grupo')[['Salary', 'EmpSatisfaction', 'EngagementSurvey']].mean()
print(resultado.round(2))

# Conferência: quantas pessoas em cada grupo
print(prod['Grupo'].value_counts())
# =========================================
# 8. FATOR ESCONDIDO — GESTOR E FONTE DE RECRUTAMENTO (PRODUCTION)
# =========================================
prod = df[df['Department'] == 'Production'].copy()
prod['Saiu_Evitavel'] = (prod['Categoria_Saida'] == 'Evitável').astype(int)

# Taxa de saída evitável por gestor (count mostra o tamanho da equipe)
print(prod.groupby('ManagerName')['Saiu_Evitavel'].agg(['mean', 'count'])
      .sort_values('mean', ascending=False).round(2))

# Taxa de saída evitável por fonte de recrutamento (só fontes com 10+ pessoas)
fonte = prod.groupby('RecruitmentSource')['Saiu_Evitavel'].agg(['mean', 'count'])
print(fonte[fonte['count'] >= 10].sort_values('mean', ascending=False).round(2))

# =========================================
# 9. TEMPO DE CASA
# =========================================
# Data de referência = última avaliação registrada na base (28/02/2019)
data_ref = df['LastPerformanceReview_Date'].max()
df['Data_Fim'] = df['DateofTermination'].fillna(data_ref)
df['Tempo_Casa_Anos'] = ((df['Data_Fim'] - df['DateofHire']).dt.days / 365.25).round(1)
df['Faixa_Tempo_Casa'] = pd.cut(df['Tempo_Casa_Anos'], [0, 2, 4, 6, 8, 20],
                                labels=['0-2 anos', '2-4 anos', '4-6 anos', '6-8 anos', '8+ anos'])
df['Ano_Contratacao'] = df['DateofHire'].dt.year

# Quem saiu ficou quanto tempo?
print(df.groupby('Termd')['Tempo_Casa_Anos'].median())

# =========================================
# 10. PERGUNTA 2 — ABSENTEÍSMO
# =========================================
print(df.groupby('Department')[['Absences', 'DaysLateLast30']].mean().round(1))
print(df.groupby('PerformanceScore')[['Absences', 'DaysLateLast30']].mean().round(1))
# Faltas quase iguais entre todos; o que separa o baixo desempenho são os ATRASOS

# =========================================
# 11. PERGUNTA 3 — DESEMPENHO x TEMPO DE CASA
# =========================================
print(pd.crosstab(df['Faixa_Tempo_Casa'], df['PerformanceScore'], normalize='index').round(2))
print(df.groupby('PerformanceScore')[['EngagementSurvey', 'EmpSatisfaction']].mean().round(2))

# =========================================
# 12. PERGUNTA 4 — REMUNERAÇÃO
# =========================================
print(df.groupby('Department')['Salary'].median().sort_values(ascending=False))
print(df.groupby('PerformanceScore')['Salary'].median())
# Quem supera a meta (Exceeds) ganha praticamente o mesmo que quem só atende (Fully Meets)

# =========================================
# 13. PERGUNTA 5 — RETENÇÃO (COORTES DE CONTRATAÇÃO)
# =========================================
print(df.groupby('Ano_Contratacao')['Termd'].agg(['mean', 'count']).round(2))
# Turma de 2011: 83 contratados, 71% já saíram

# =========================================
# 14. EXPORTAR BASE TRATADA PARA O POWER BI
# =========================================
colunas = ['EmpID', 'Employee_Name', 'Department', 'Position', 'ManagerName',
           'RecruitmentSource', 'PerformanceScore', 'Sex', 'MaritalDesc',
           'Salary', 'Termd', 'TermReason', 'Categoria_Saida', 'EmploymentStatus',
           'DateofHire', 'DateofTermination', 'Ano_Contratacao',
           'Tempo_Casa_Anos', 'Faixa_Tempo_Casa', 'EngagementSurvey',
           'EmpSatisfaction', 'SpecialProjectsCount', 'DaysLateLast30', 'Absences']
saida = df[colunas].copy()
saida['Categoria_Saida'] = saida['Categoria_Saida'].fillna('Ativo')
saida.to_csv('hr_tratado.csv', index=False, encoding='utf-8-sig')
print('Base tratada exportada:', saida.shape)
