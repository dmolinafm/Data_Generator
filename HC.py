from faker import Faker
import pandas as pd
import random
import csv
from sim_hc_number import valores_absolutos, number_hc

fake = Faker('es_MX')
registros = []

Dir_number = valores_absolutos["directores"]
Gte_number = valores_absolutos["gerentes"]
Lid_number = valores_absolutos["lideres"]
Exec_number = valores_absolutos["ejecutivos"]

directores = []
gerentes = []
lideres = []
executivos = []

for i in range(Dir_number):
    Dir = fake.name()
    Dir_id = fake.unique.random_int(min=1000, max=9999)
    directores.append({'Director': Dir, 'Director_ID': Dir_id})

for i in range(Gte_number):
    dir_selec = random.choice(directores)
    Gte = fake.name()
    Gte_id = fake.unique.random_int(min=1000, max=9999)
    gerentes.append({'Gerente': Gte, 'Gerente_ID': Gte_id, 'Director': dir_selec['Director'], 'Director_ID': dir_selec['Director_ID']})

for i in range(Lid_number):
    gte_elegido = random.choice(gerentes)
    Lid = fake.name()
    Lid_id = fake.unique.random_int(min=1000, max=9999)
    lideres.append({'Líder': Lid, 'Líder_ID': Lid_id, 'Gerente': gte_elegido['Gerente'],'Gerente_ID': gte_elegido['Gerente_ID'], 'Director': gte_elegido['Director'], 'Director_ID': gte_elegido['Director_ID']})

for i in range(Exec_number):
    lid_selec = random.choice(lideres)
    Exec = fake.name()
    Exec_id = fake.unique.random_int(min=1000, max=9999)
    executivos.append({'Ejecutivo': Exec, 'Ejecutivo_ID': Exec_id, 'Líder': lid_selec['Líder'], 'Líder_ID': lid_selec['Líder_ID'], 'Gerente': lid_selec['Gerente'], 'Gerente_ID': lid_selec['Gerente_ID'], 'Director': lid_selec['Director'], 'Director_ID': lid_selec['Director_ID']})

df_executivos = pd.DataFrame(executivos)
org=df_executivos.to_csv('org_chart.csv', index=False, quoting=csv.QUOTE_NONNUMERIC)

print("HC:", number_hc, "| cuotas: ", valores_absolutos)
print("listas:", {'Directores': len(directores), 'Gerentes': len(gerentes), 'Líderes': len(lideres), 'Ejecutivos': len(executivos)})


