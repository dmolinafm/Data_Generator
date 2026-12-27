import random as rd
import faker
import pandas as pd
import csv

fake = faker.Faker('es_MX')
oportunidades = []

for _ in range(100):
    oportunidad = {
        'Oportunidad_ID': fake.unique.random_int(min=1000, max=9999),
        'Nombre_Oportunidad': fake.bs(),
        'Monto': round(rd.uniform(10000, 1000000), 2),
        'Fecha_Cierre': fake.date_between(start_date='-1y', end_date='+1y'),
        'Probabilidad': rd.randint(10, 90),
        'Etapa': rd.choice(['Prospección', 'Calificación', 'Propuesta', 'Negociación', 'Cierre']),
        'Cliente': fake.company(),
        'Industria': rd.choice(['Tecnología', 'Salud', 'Finanzas', 'Manufactura', 'Retail']),
        'Región': rd.choice(['Norteamérica', 'Europa', 'Asia', 'Latinoamérica']),
        'Fuente': rd.choice(['Marketing', 'Referido', 'Evento', 'Redes Sociales'])
    }
    oportunidades.append(oportunidad)

df_oportunidades = pd.DataFrame(oportunidades)
df_oportunidades.to_csv('oportunidades.csv', index=False, quoting=csv.QUOTE_NONNUMERIC)