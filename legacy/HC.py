from faker import Faker
import pandas as pd
import random
import csv
from legacy.sim_totals import absolute_values, number_hc

fake = Faker('es_MX')
registros = []

Dir_number = absolute_values["directors"]
Mng_number = absolute_values["managers"]
TmL_number = absolute_values["leaders"]
Exec_number = absolute_values["executives"]

directors = []
managers = []
leaders = []
executives = []

for i in range(Dir_number):
    Dir = fake.name()
    Dir_id = f"D-{fake.unique.random_int(min=10000, max=99999)}"
    directors.append({'Director': Dir, 'Director_ID': Dir_id})

for i in range(Mng_number):
    dir_select = random.choice(directors)
    Mng = fake.name()
    Mng_id = f"M-{fake.unique.random_int(min=10000, max=99999)}"
    managers.append({'Manager': Mng, 'Manager_ID': Mng_id, 'Director': dir_select['Director'], 'Director_ID': dir_select['Director_ID']})

for i in range(TmL_number):
    mng_select = random.choice(managers)
    TmL = fake.name()
    TmL_id = f"L-{fake.unique.random_int(min=10000, max=99999)}"
    leaders.append({'LLeader': TmL, 'LLeader_ID': TmL_id, 'Manager': mng_select['Manager'], 'Manager_ID': mng_select['Manager_ID'], 'Director': mng_select['Director'], 'Director_ID': mng_select['Director_ID']})

for i in range(Exec_number):
    TmL_selec = random.choice(leaders)
    Exec = fake.name()
    Exec_id = f"E-{fake.unique.random_int(min=10000, max=99999)}"
    executives.append({'Ejecutivo': Exec, 'Ejecutivo_ID': Exec_id, 'LLeader': TmL_selec['LLeader'], 'LLeader_ID': TmL_selec['LLeader_ID'], 'Manager': TmL_selec['Manager'], 'Manager_ID': TmL_selec['Manager_ID'], 'Director': TmL_selec['Director'], 'Director_ID': TmL_selec['Director_ID']})

df_executives = pd.DataFrame(executives)
org=df_executives.to_csv('org_chart.csv', index=False, quoting=csv.QUOTE_NONNUMERIC)

print("HC:", number_hc, "| cuotas: ", absolute_values)
print("listas:", {'Directores': len(directors), 'Gerentes': len(managers), 'Líderes': len(leaders), 'Ejecutivos': len(executives)})

