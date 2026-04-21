from my_function import *
from my_solver import *
import random

def generate_singleMarket_instance(n, piecewise = True, beta_max = 1.0, mode = 'random', B_rate = 0.4):
    # set the lower and upper bounds for a and f
    LB, UB = 0, 20
    mu = (LB + UB) / 2

    # generate the effective demand function
    if piecewise:
        # =====
        # t2 is the y-intercept of the function
        # s2 * w + t2 = s2 * (w - u) + s1 * u ---> t2 = (s1 - s2) * u
        # =====
        s1 = 1.0
        s2 = 0.6
        t1 = 0
        t2 = 0.1 * n * mu  # corresponding to u = 0.25 * n * mu in the paper
        B = B_rate * n * mu
        g = ThreePiecewiseFunction(s1, t1, s2, t2, B)
        if g.is_valid() is False:
            print('Error: the three piecewise function is not valid.')
    else:
        K = 0.5 * n * mu
        g = NegExponentialFunction(K)

    # generate a and f
    a = [0] * n  # a[j] is the attractiveness of facility j
    f = [0] * n  # f[j] is the construction cost for opening a facility at location j

    if mode == 'random':
        for j in range(n):
            while True:
                a[j], f[j] = random.randint(LB, UB), random.uniform(LB, UB)
                if g.at(a[j]) > 0 and f[j] / g.at(a[j]) <= beta_max:
                    break

    elif mode == 'similar':
        for j in range(n):
            while True:
                if j == 0:
                    a[j], f[j] = random.randint(LB, UB), random.uniform(LB, UB)
                else:
                    a[j] = random.randint(LB, UB)
                    f[j] = (g.at(a[j]) - g.at(a[0]) + f[0]) * random.uniform(0.9, 1.1)  # want: g(a[j]) - f[j] = g(a[0]) - f[0]
                    if f[j] < 0:
                        continue
                if g.at(a[j]) > 0 and f[j] / g.at(a[j]) <= beta_max:
                    break

    # normalize a
    if isinstance(g, ThreePiecewiseFunction):
        a = list(map(lambda x: min(x, g.second_intersection()), a))

    return SingleMarketProblem(n, a, f, g)

def generate_multiMarket_instance(m, n, piecewise = True, beta_max = 1.0, mode = 'random', B_rate = 0.4):
    # set the lower and upper bounds for a and f
    LB, UB = 0, 20
    mu = (LB + UB) / 2

    # generate the effective demand function
    gs = []
    for i in range(m):
        noise = random.uniform(0.8, 1.2)
        if piecewise:
            s1 = 1.0
            s2 = 0.6
            t1 = 0
            t2 = 0.1 * n * mu  # corresponding to u = 0.25 * n * mu in the paper
            B = (B_rate * n * mu) * noise
            g = ThreePiecewiseFunction(s1, t1, s2, t2, B)
            if g.is_valid() is False:
                print('Error: the three piecewise function is not valid.')
        else:
            K = (0.5 * n * mu) * noise
            g = NegExponentialFunction(K)
        gs.append(g)

    # generate a and f
    f = [0] * n                      # f[j] is the construction cost for opening a facility at location j
    a = [[0] * n for _ in range(m)]  # a[i][j] is the attractiveness of facility j to market i

    if mode == 'random':
        for j in range(n):
            while True:
                for i in range(m):
                    a[i][j] = random.randint(LB, UB)
                f[j] = random.uniform(LB, UB * m)

                revenue = sum(gs[i].at(a[i][j]) for i in range(m))
                if revenue > 0 and f[j] / revenue <= beta_max:
                    break

    elif mode == 'similar':
        revenues = [0] * n
        for j in range(n):
            while True:
                facility_size = random.randint(LB, UB)
                for i in range(m):
                    a[i][j] = int(facility_size * random.uniform(0, 3))
                revenues[j] = sum(gs[i].at(a[i][j]) for i in range(m))

                if j == 0:
                    f[j] = random.uniform(LB, UB * m)
                else:
                    f[j] = (revenues[j] - revenues[0] + f[0]) * random.uniform(0.9, 1.1)  # want: rev[j] - f[j] = rev[0] - f[0]
                    if f[j] < 0:
                        continue
                if revenues[j] > 0 and f[j] / revenues[j] <= beta_max:
                    break

    # normalize a
    if isinstance(gs[i], ThreePiecewiseFunction):
        nor_a = []
        for i in range(m):
            nor_a.append([min(a[i][j], gs[i].second_intersection()) for j in range(n)])
        a = nor_a

    return MultiMarketProblem(m, n, a, f, gs)
