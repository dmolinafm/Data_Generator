import random as rd

number_hc = rd.randint(150, 9500)

#Definimos los rangos para los roles
rangos = {
    "ejecutivos": (80, 85),
    "lideres": (10, 12),
    "gerentes": (3, 5),
    "directores": (1, 2)
}

#Definimos los mínimos y máximos para cada rol
v=list(rangos.keys())
vmin=[rangos[k][0] for k in v]
vmax=[rangos[k][1] for k in v]
objetivo = 100

#Abrimos la lista de porcentajes y calculamos los valores para cada rol
pcts = []
for i in range(len(rangos)-1):
    rest_min = sum(vmin[i+1:])
    rest_max = sum(vmax[i+1:])
    lo = max(vmin[i], objetivo - rest_max)
    hi = min(vmax[i], objetivo - rest_min)
    pct = rd.randint(lo, hi)
    pcts.append(pct)
    objetivo -= pct

# Agregamos el último valor a la lista de porcentajes
pcts.append(objetivo)
resultado = dict(zip(v, pcts))

#Vamos a obtener los valores absolutos para cada rol a partir de una función que calcule el porcentaje de cada rol en relación al número total de empleados
def obtener_valores_absolutos(porcentajes: dict[str, int], total: int) -> dict[str, int]:
    exactos = {rol: porcentaje * total / 100 for rol, porcentaje in porcentajes.items()}
    base = {rol: int(valor) for rol, valor in exactos.items()}

    faltan = total - sum(base.values())
    sobrantes = {rol: exactos[rol] - base[rol] for rol in porcentajes}

    orden = sorted(sobrantes, key=lambda rol: sobrantes[rol], reverse=True)
    for i in range(faltan):
        base[orden[i % len(orden)]] += 1

    return base

valores_absolutos = obtener_valores_absolutos(resultado, number_hc)
assert sum(valores_absolutos.values()) == number_hc, "La suma de los valores absolutos no coincide con el número total de empleados."
