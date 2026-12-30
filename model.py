# Solver model (OR-Tools CP-SAT) for instance FG-5A09D5033E
from ortools.sat.python import cp_model
import json

jobs = [f"J{i}" for i in range(1, 19)]
lines = [f"M{i}" for i in range(1, 7)]

# Cost of each job on M1..M6
rows = [
 [12,13,10,1,10,12], [12,7,9,13,1,7],  [13,1,9,10,8,7],   # J1-J3
 [12,2,11,8,13,11],  [13,7,9,3,8,13],  [8,13,8,9,7,1],    # J4-J6
 [12,11,10,8,10,1],  [13,7,10,10,12,1],[13,9,13,9,7,1],   # J7-J9
 [13,12,12,10,1,11], [3,11,8,13,8,10], [2,10,10,11,13,11],# J10-J12
 [11,11,3,7,12,13],  [10,11,8,1,10,13],[12,2,9,10,8,1],   # J13-J15
 [1,8,13,7,8,11],    [10,12,3,8,11,10],[10,11,13,7,1,8],  # J16-J18
]
cost = {j: dict(zip(lines, r)) for j, r in zip(jobs, rows)}

# Section B clearances. J9 keeps M6: Section G waives the Section F bar.
allowed = {
 "J1":"1246", "J2":"1235", "J3":"245",  "J4":"12",   "J5":"1234", "J6":"2346",
 "J7":"136",  "J8":"136",  "J9":"1346", "J10":"145", "J11":"134", "J12":"14",
 "J13":"123", "J14":"45",  "J15":"1246","J16":"1256","J17":"346", "J18":"35",
}

m = cp_model.CpModel()
x = {(j, l): m.NewBoolVar(f"{j}_{l}") for j in jobs for l in lines}

for j in jobs:
    m.AddExactlyOne(x[j, l] for l in lines)
    for l in lines:
        if l[1] not in allowed[j]:
            m.Add(x[j, l] == 0)

# Section A: at most 4 jobs per line
for l in lines:
    m.Add(sum(x[j, l] for j in jobs) <= 4)

# Section E2: M1 runs exactly 3 jobs
m.Add(sum(x[j, "M1"] for j in jobs) == 3)

# Section C: separations
for a, b in [("J18","J5"), ("J11","J14"), ("J11","J2"), ("J1","J10"), ("J16","J3")]:
    for l in lines:
        m.AddBoolOr([x[a, l].Not(), x[b, l].Not()])

# Section D: first job needs a strictly lower tier number
tier = {j: sum(int(l[1]) * x[j, l] for l in lines) for j in jobs}
for a, b in [("J1","J10"), ("J17","J8"), ("J14","J2"), ("J1","J9")]:
    m.Add(tier[a] + 1 <= tier[b])

m.Minimize(sum(cost[j][l] * x[j, l] for j in jobs for l in lines))

solver = cp_model.CpSolver()
status = solver.Solve(m)
assert status == cp_model.OPTIMAL, solver.StatusName(status)

assignment = {j: next(l for l in lines if solver.Value(x[j, l])) for j in jobs}
total = sum(cost[j][assignment[j]] for j in jobs)
print(json.dumps({"assignment": assignment, "objective": total}))
