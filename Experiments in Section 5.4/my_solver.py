from my_function import *
from gurobipy import *
import time
import itertools

MY_INF = 99999
MY_EPS = 0.0001

class SingleMarketProblem:
    def __init__(self, n, a, f, g):
        self.n = n  # number of facilities
        self.a = a  # attractiveness level
        self.f = f  # construction cost
        self.g = g  # effecitve demand function
        self.J_set = list(range(self.n))  # set of facilities

    def __str__(self):
        s = f'Number of facilties: {self.n}\n'
        s += f'Attractiveness level: {self.a}\n'
        s += f'Construction cost: {self.f}\n'
        s += f'Effective demand: {self.g.__str__()}\n'
        return s

    def is_piecewise(self):
        if self.g.get_name() not in ['PiecewiseFunction', 'ThreePiecewiseFunction']:
            return False
        return True

    def to_file(self, file_path):
        with open(file_path, mode = 'w', encoding = 'UTF-8') as f:
            formatted_f = ' '.join([f'{val:.5f}' for val in self.f])
            formatted_a = ' '.join([str(val) for val in self.a])

            f.write(f'{self.n}\n')
            f.write(f'{formatted_f}\n')
            f.write(f'{formatted_a}\n')

            f.write(f'{self.g.get_name()}\n')
            if self.g.get_name() == 'ThreePiecewiseFunction':
                f.write(f'{self.g.s1:.5f} {self.g.t1:.5f} {self.g.s2:.5f} {self.g.t2:.5f} {self.g.B:.5f}\n')
            elif self.g.get_name() == 'NegExponentialFunction':
                f.write(f'{self.g.K:.5f}\n')
            else:
                raise Exception('Error: the way to write the function is not defined.')

    def read_file(self, file_path):
        with open(file_path, mode = 'r', encoding = 'UTF-8') as f:
            self.n = int(f.readline().strip())
            self.J_set = list(range(self.n))

            self.f = [float(val) for val in f.readline().split()]
            self.a = [float(val) for val in f.readline().split()]
            self.a = [int(v) if v.is_integer() else v for v in self.a]

            g_name = f.readline().strip()
            params = [float(val) for val in f.readline().split()]
            if g_name == 'ThreePiecewiseFunction':
                self.g = ThreePiecewiseFunction(params[0], params[1], params[2], params[3], params[4])
            elif g_name == 'NegExponentialFunction':
                self.g = NegExponentialFunction(params[0])
            else:
                raise Exception('Error: incorrect function name in the file.')

class MultiMarketProblem:
    def __init__(self, m, n, a, f, g):
        self.m = m  # number of markets
        self.n = n  # number of facilities
        self.a = a  # attractiveness level
        self.f = f  # construction cost
        self.g = g  # effecitve demand functions
        self.I_set = list(range(self.m))  # set of markets
        self.J_set = list(range(self.n))  # set of facilities

    def __str__(self):
        s = f'Number of markets: {self.m}\n'
        s += f'Number of facilties: {self.n}\n'
        s += f'Attractiveness level: {self.a}\n'
        s += f'Construction cost: {self.f}\n'
        for i in range(self.m):
            s += f'Effective demand: {self.g[i].__str__()}\n'
        return s

    def all_piecewise(self):
        for i in self.I_set:
            if self.g[i].get_name() not in ['PiecewiseFunction', 'ThreePiecewiseFunction']:
                return False
        return True

    def to_file(self, file_path):
        with open(file_path, mode = 'w', encoding = 'UTF-8') as f:
            formatted_f = ' '.join([f'{val:.5f}' for val in self.f])
            f.write(f'{self.m} {self.n}\n')
            f.write(f'{formatted_f}\n')

            for i in self.I_set:
                formatted_row = ' '.join([str(val) for val in self.a[i]])
                f.write(f'{formatted_row}\n')

            for i in self.I_set:
                f.write(f'{self.g[i].get_name()}\n')
                if self.g[i].get_name() == 'ThreePiecewiseFunction':
                    f.write(f'{self.g[i].s1:.5f} {self.g[i].t1:.5f} {self.g[i].s2:.5f} {self.g[i].t2:.5f} {self.g[i].B:.5f}\n')
                elif self.g[i].get_name() == 'NegExponentialFunction':
                    f.write(f'{self.g[i].K:.5f}\n')
                else:
                    raise Exception('Error: the way to write the function is not defined.')

    def read_file(self, file_path):
        with open(file_path, mode = 'r', encoding = 'UTF-8') as f:
            self.m, self.n = map(int, f.readline().split())
            self.I_set = list(range(self.m))
            self.J_set = list(range(self.n))

            self.f = [float(val) for val in f.readline().split()]
            self.a = []
            for _ in range(self.m):
                vals = [float(val) for val in f.readline().split()]
                vals = [int(v) if v.is_integer() else v for v in vals]
                self.a.append(vals)

            self.g = []
            for _ in range(self.m):
                g_name = f.readline().strip()
                params = [float(val) for val in f.readline().split()]
                if g_name == ThreePiecewiseFunction.get_name():
                    self.g.append(ThreePiecewiseFunction(params[0], params[1], params[2], params[3], params[4]))
                elif g_name == NegExponentialFunction.get_name():
                    self.g.append(NegExponentialFunction(params[0]))
                else:
                    raise Exception('Error: incorrect function name in the file.')

class SingleMarketSolution:
    def __init__(self, problem, x):
        self.p = problem
        self.x = x   # input quantity in period t
        self.obj = 0
        self.update_obj()

    def __str__(self):
        return f'Solution: {self.x}'

    def get_sol(self):
        return self.x

    def update_obj(self):
        a_sum = sum(self.p.a[j] * self.x[j] for j in self.p.J_set)
        f_sum = sum(self.p.f[j] * self.x[j] for j in self.p.J_set)
        self.obj = self.p.g.at(a_sum) - f_sum

    def print_profit(self):
        print(f'Profit: {self.obj}')

    def print_solution(self):
        print(f'Solution: {self.x}')

class MultiMarketSolution:
    def __init__(self, problem, x):
        self.p = problem
        self.x = x   # input quantity in period t
        self.obj = 0
        self.update_obj()

    def __str__(self):
        return f'Solution: {self.x}'

    def get_sol(self):
        return self.x

    def update_obj(self):
        revenue = 0
        for i in self.p.I_set:
            a_sum = sum(self.p.a[i][j] * self.x[j] for j in self.p.J_set)
            revenue += self.p.g[i].at(a_sum)
        f_sum = sum(self.p.f[j] * self.x[j] for j in self.p.J_set)
        self.obj = revenue - f_sum

    def print_profit(self):
        print(f'Profit: {self.obj}')

    def print_solution(self):
        print(f'Solution: {self.x}')

class SingleMarketOptSolver():
    record_time = False

    def __init__(self):
        pass

    def solve(self, problem, relaxed = False, print_detail = False):
        p = problem
        if p.is_piecewise() is False:
            raise Exception('Error: the function is not a piecewise linear function, please call solve_kink to solve the problem.')

        s_time = time.time()
        model = Model('model')
        if not print_detail:
            model.Params.OutputFlag = 0

        # decision variables
        x_type = (GRB.CONTINUOUS if relaxed else GRB.BINARY)
        x = model.addVars(p.J_set, lb = 0, ub = 1, vtype = x_type, name = 'x')
        r = model.addVar(lb = 0, vtype = GRB.CONTINUOUS, name = 'r')

        # objective value
        model.setObjective(r - quicksum(p.f[j] * x[j] for j in p.J_set), GRB.MAXIMIZE)

        # constraints
        if p.g.get_name() == 'PiecewiseFunction':
            for seg in p.g.segments:
                model.addConstr(r <= seg.slope * (quicksum(p.a[j] * x[j] for j in p.J_set) - seg.x) + seg.y)
        else:
            model.addConstr(r <= p.g.s1 * (quicksum(p.a[j] * x[j] for j in p.J_set)) + p.g.t1)
            model.addConstr(r <= p.g.s2 * (quicksum(p.a[j] * x[j] for j in p.J_set)) + p.g.t2)
            model.addConstr(r <= p.g.B)

        # optimize
        model.optimize()
        e_time = time.time()

        x_values = model.getAttr('X', x)
        x_list = [x_values[j] for j in p.J_set]
        if SingleMarketOptSolver.record_time is True:
            return SingleMarketSolution(p, x_list), e_time - s_time
        else:
            return SingleMarketSolution(p, x_list)

    def solve_kink(self, problem, relaxed = False, print_detail = False):
        p = problem
        p_new = p
        if p.g.get_name() not in ['PiecewiseFunction', 'ThreePiecewiseFunction']:
            p_new.g = p.g.piecewise(sum(p.a))
        return self.solve(p_new, relaxed, print_detail)

    def complete_enumeration(self, problem):
        p = problem
        if p.n >= 15:
            print(f'Error: number of facilities = {p.n}; complete enumeration may takes a huge amount of time.')
            return

        opt_profit, opt_sol = -1, None
        candidates = list(itertools.product([0, 1], repeat = p.n))
        for can in candidates:
            sol = SingleMarketSolution(p, list(can))
            if sol.obj > opt_profit:
                opt_profit, opt_sol = sol.obj, sol
        return opt_sol

class MultiMarketOptSolver():
    record_time = False

    def __init__(self):
        pass

    def solve(self, problem, relaxed = False, print_detail = False):
        p = problem
        if p.all_piecewise() is False:
            raise Exception('Error: the function is not a piecewise linear function, please call solve_kink().')

        s_time = time.time()
        model = Model('model')
        if not print_detail:
            model.Params.OutputFlag = 0

        # decision variables
        x_type = (GRB.CONTINUOUS if relaxed else GRB.BINARY)
        x = model.addVars(p.J_set, lb = 0, ub = 1, vtype = x_type, name = 'x')
        r = model.addVars(p.I_set, lb = 0, vtype = GRB.CONTINUOUS, name = 'r')

        # objective value
        model.setObjective(quicksum(r[i] for i in p.I_set) - quicksum(p.f[j] * x[j] for j in p.J_set), GRB.MAXIMIZE)

        # constraints
        for i in p.I_set:
            if p.g[i].get_name() == 'PiecewiseFunction':
                for seg in p.g[i].segments:
                    model.addConstr(r[i] <= seg.slope * (quicksum(p.a[i][j] * x[j] for j in p.J_set) - seg.x) + seg.y)
            else:
                model.addConstr(r[i] <= p.g[i].s1 * (quicksum(p.a[i][j] * x[j] for j in p.J_set)) + p.g[i].t1)
                model.addConstr(r[i] <= p.g[i].s2 * (quicksum(p.a[i][j] * x[j] for j in p.J_set)) + p.g[i].t2)
                model.addConstr(r[i] <= p.g[i].B)

        # optimize
        model.optimize()
        e_time = time.time()

        x_values = model.getAttr('X', x)
        x_list = [x_values[j] for j in p.J_set]
        if MultiMarketOptSolver.record_time is True:
            return MultiMarketSolution(p, x_list), e_time - s_time
        else:
            return MultiMarketSolution(p, x_list)

    def solve_kink(self, problem, relaxed = False, print_detail = False):
        p = problem
        p_new = p
        for i in p.I_set:
            if p.g[i].get_name() not in ['PiecewiseFunction', 'ThreePiecewiseFunction']:
                p_new.g[i] = p.g[i].piecewise(sum(p.a[i]))
        return self.solve(p_new, relaxed, print_detail)

    def complete_enumeration(self, problem):
        p = problem
        if p.n >= 15:
            print(f'Error: number of facilities = {p.n}; complete enumeration may takes a huge amount of time.')
            return

        opt_profit, opt_sol = -1, None
        candidates = list(itertools.product([0, 1], repeat = p.n))
        for can in candidates:
            sol = MultiMarketSolution(p, list(can))
            if sol.obj > opt_profit:
                opt_profit, opt_sol = sol.obj, sol
        return opt_sol

class SingleMarketApproxSolver():
    record_time = False

    def __init__(self):
        pass

    def solve(self, problem):
        p = problem
        s_time = time.time()

        sorted_id = sorted(p.J_set, key = lambda x: -p.a[x] / max(p.f[x], MY_EPS))
        candidates = []

        # open each facility alone
        for j in sorted_id:
            sol = [0] * p.n
            sol[j] = 1
            candidates.append(list(sol))

        # keep opening facilities
        sol = [0] * p.n
        for j in sorted_id:
            sol[j] = 1
            candidates.append(list(sol))

        opt_profit, opt_sol = -1, None
        for can in candidates:
            sol = SingleMarketSolution(p, can)
            if sol.obj > opt_profit:
                opt_profit, opt_sol = sol.obj, sol

        e_time = time.time()
        if SingleMarketApproxSolver.record_time is True:
            return opt_sol, e_time - s_time
        else:
            return opt_sol

class MultiMarketApproxSolver():
    record_time = False

    def __init__(self):
        pass

    def solve(self, problem, augmented = False):
        p = problem
        s_time = time.time()

        mmos = MultiMarketOptSolver()
        mmos_time = MultiMarketOptSolver.record_time

        MultiMarketOptSolver.record_time = False
        sol_LP = mmos.solve_kink(p, relaxed = True).get_sol()
        MultiMarketOptSolver.record_time = mmos_time

        sol_int = [1 if abs(sol_LP[j] - 1) < 0.001 else 0 for j in p.J_set]
        sol_fra_cnt = 0
        candidates = []
        for j in p.J_set:
            if 0 < sol_LP[j] < 1:
                sol_fra_cnt += 1
                can = [0] * p.n
                can[j] = 1
                candidates.append(can)
                if augmented:
                    can = list(sol_int)
                    can[j] = 1
                    candidates.append(can)
        candidates.append(sol_int)

        if sol_fra_cnt > p.m:
            print('Warnning: there are more than m fractional components.')

        opt_profit, opt_sol = -1, None
        for can in candidates:
            sol = MultiMarketSolution(p, can)
            if sol.obj > opt_profit:
                opt_profit, opt_sol = sol.obj, sol

        e_time = time.time()
        if MultiMarketApproxSolver.record_time is True:
            return opt_sol, e_time - s_time
        else:
            return opt_sol

class GreedySolver:  # for both types of problems
    record_time = False

    def __init__(self):
        pass

    def solve(self, problem):
        p = problem
        s_time = time.time()

        sol_greedy = [0] * p.n
        while True:
            opt_improvement, opt_j = -MY_INF, None
            for j in p.J_set:
                if sol_greedy[j] == 1:
                    continue

                sol_greedy[j] = 1
                sol_after = (SingleMarketSolution(p, sol_greedy) if isinstance(p, SingleMarketProblem) else MultiMarketSolution(p, sol_greedy))

                sol_greedy[j] = 0
                sol_before = (SingleMarketSolution(p, sol_greedy) if isinstance(p, SingleMarketProblem) else MultiMarketSolution(p, sol_greedy))

                cur_improvement = sol_after.obj - sol_before.obj
                # if cur_improvement > opt_improvement or (cur_improvement == opt_improvement and p.f[j] < p.f[opt_j]):
                if cur_improvement > opt_improvement:  # for current instances, it is almost impossible to have a tie
                    opt_improvement = cur_improvement
                    opt_j = j

            if opt_improvement <= 0:
                break
            else:
                sol_greedy[opt_j] = 1

        e_time = time.time()
        opt_sol = (SingleMarketSolution(p, sol_greedy) if isinstance(p, SingleMarketProblem) else MultiMarketSolution(p, sol_greedy))
        if GreedySolver.record_time is True:
            return opt_sol, e_time - s_time
        else:
            return opt_sol
