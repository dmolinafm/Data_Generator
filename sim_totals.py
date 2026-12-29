import random as rd

number_hc = rd.randint(100, 300)

#Define ranges for each role in the organization
ranges = {
    "executives": (80, 85),
    "leaders": (10, 12),
    "managers": (3, 5),
    "directors": (1, 2)
}

#Define the minimum and maximum values for each role
v=list(ranges.keys())
vmin=[ranges[k][0] for k in v]
vmax=[ranges[k][1] for k in v]
target = 100

#create a list to store the percentages for each role
pcts = []
for i in range(len(ranges)-1):
    rem_min = sum(vmin[i+1:])
    rem_max = sum(vmax[i+1:])
    lo = max(vmin[i], target  - rem_max)
    hi = min(vmax[i], target  - rem_min)
    pct = rd.randint(lo, hi)
    pcts.append(pct)
    target  -= pct

# Append the last role's percentage to ensure the total sums to 100
pcts.append(target )
output = dict(zip(v, pcts))

#Get the absolute values for each role based on the percentages and total headcount
def get_absolute_values(percentages: dict[str, int], total: int) -> dict[str, int]:
    exact_values = {role: percentage * total / 100 for role, percentage in percentages.items()}
    base = {role: int(value) for role, value in exact_values.items()}

    missing = total - sum(base.values())
    extras = {role: exact_values[role] - base[role] for role in percentages}

    order = sorted(extras, key=lambda rol: extras[rol], reverse=True)
    for i in range(missing):
        base[order[i % len(order)]] += 1

    return base

absolute_values = get_absolute_values(output, number_hc)
assert sum(absolute_values.values()) == number_hc, "La suma de los valores absolutos no coincide con el número total de empleados."

#Calculate the estimated total number of accounts based on the number of executives and the average number of accounts per executive for both SMEs and large companies
n_exec = absolute_values["executives"]

# Estimate the total number of accounts based on the average number of accounts per executive for SMEs and large companies
pct_smb = 0.35
pct_corp = 1 - pct_smb
avg_smb = (120 + 180) / 2
avg_corp = (18 + 35) / 2

weight = pct_smb * avg_smb + pct_corp * avg_corp
est_total_acc = round(n_exec * weight)

# Calculate the number of executives for SMEs and large companies based on the percentage of each type
n_smb_exec = round(n_exec * pct_smb)
n_corp_exec = n_exec - n_smb_exec

acc_per_rep = (
    [rd.randint(120, 180) for _ in range(n_smb_exec)]
    + [rd.randint(18, 35) for _ in range(n_corp_exec)]
)
rd.shuffle(acc_per_rep)
real_total_acc = sum(acc_per_rep)