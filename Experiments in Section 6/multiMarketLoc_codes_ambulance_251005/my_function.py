import math
import matplotlib.pyplot as plt

class Segment:
    def __init__(self, x, y, slope):
        # the line passes through (x, y) and has the given slope
        self.x = x
        self.y = y
        self.slope = slope

    def __str__(self):
        return f'Line: y = {self.slope:.3f} * (x - {self.x:.3f}) + {self.y:.3f}'

    def at(self, x):
        return self.slope * (x - self.x) + self.y

class myFunction:  # an abstract class
    def __init__(self):
        pass

    def at(self):
        pass  # a virtual function which will be overriden by child classes

    def draw(self, x_lim = 100):
        x_values = []
        y_values = []
        for x in range(x_lim * 10 + 1):
            x_values.append(x / 10)
            y_values.append(self.at(x / 10))

        plt.xlabel('a')
        plt.ylabel('g(a)')
        plt.plot(x_values, y_values)
        plt.show()

class PiecewiseFunction(myFunction):
    @classmethod
    def get_name(self):
        return 'PiecewiseFunction'

    def __init__(self):
        self.seg_cnt = 0
        self.segments = []

    def __str__(self):
        s = PiecewiseFunction.get_name() + '\n'
        s += str(self.seg_cnt) + ' segemnts: \n'
        for i in range(self.seg_cnt):
            s += self.segments[i].__str__() + '\n'
        return s

    def add_segment(self, segment):
        self.seg_cnt += 1
        self.segments.append(segment)
        self.segments.sort(key = lambda x: x.slope, reverse = True)

    def at(self, x):
        v_min = self.segments[0].at(x)
        for seg in self.segments:
            v_min = min(v_min, seg.at(x))
        return v_min

class ThreePiecewiseFunction(PiecewiseFunction):
    @classmethod
    def get_name(self):
        return 'ThreePiecewiseFunction'

    def __init__(self, s1, t1, s2, t2, B):
        if s1 < s2:
            raise ValueError('Error: the slope of the first segment is smaller than that of the second segment.')
        self.s1 = s1  # the slope of the first segment
        self.t1 = t1  # the y-intercept of the first segment
        self.s2 = s2  # the slope of the second segment
        self.t2 = t2  # the y-intercept of the second segment
        self.B = B    # the upper bound

    def __str__(self):
        s = ThreePiecewiseFunction.get_name() + '\n'
        s += f'line 1: y = {self.s1:.5f} x + {self.t1:.5f}\n'
        s += f'line 2: y = {self.s2:.5f} x + {self.t2:.5f}\n'
        s += f'line 3: y = {self.B:.5f}'
        return s

    def first_intersection(self):
        return (self.t2 - self.t1) / (self.s1 - self.s2)

    def second_intersection(self):
        return (self.B - self.t2) / self.s2

    def is_valid(self):
        return self.second_intersection() > self.first_intersection()

    def at(self, x):
        return min(self.s1 * x + self.t1, self.s2 * x + self.t2, self.B)

class NegExponentialFunction(myFunction):
    @classmethod
    def get_name(self):
        return 'NegExponentialFunction'

    def __init__(self, K, K2):
        self.K = K
        self.K2 = K2

    def __str__(self):
        s = NegExponentialFunction.get_name() + '\n'
        s += f'y = {self.K} * (1 - e^(-x * {self.K2}))'
        return s

    def at(self, x):
        return self.K * (1 - math.exp(-x * self.K2))

    def piecewise(self, x_lim):
        pf = PiecewiseFunction()
        for x in range(0, x_lim):
            y = self.at(x)
            s = self.at(x + 1) - self.at(x)
            pf.add_segment(Segment(x, y, s))
        pf.add_segment(Segment(x_lim, pf.at(x_lim), 0))
        return pf

def draw_together(functions, x_lim = 100):
    import seaborn as sns

    plt.figure(figsize = (8, 5))
    colors = sns.color_palette('pastel')

    for i, func in enumerate(functions):
        x_values = []
        y_values = []
        for x in range(x_lim * 10 + 1):
            x_values.append(x / 10)
            y_values.append(func.at(x / 10))

        color = colors[i % len(colors)]
        plt.plot(x_values, y_values, color = color, label = func.get_name())

    plt.xlabel('a')
    plt.ylabel('g(a)')
    plt.legend()
    plt.show()
