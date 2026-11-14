import numpy as np
from scipy.optimize import curve_fit, fsolve
import matplotlib.pyplot as plt
import warnings

zyklen_fuer_prognose = [0, 1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 11000, 12000, 13000, 14000, 15000, 20000]
kapazitaet_fuer_prognose = []

zyklen = np.array([
    0.0, 71.35135135135134, 130.8108108108108, 190.2702702702702, 344.8648648648648, 487.5675675675675,
    630.2702702702702, 963.2432432432431, 1284.324324324324, 1641.081081081081, 1926.486486,
    2235.675676, 2544.86486, 2865.945946, 3187.027027, 3508.108108, 3817.297297, 4138.378378,
    4507.027027, 4816.216216, 5149.189189, 5470.27027, 5767.567568, 6088.648649, 6421.621622,
    6730.810811, 7051.891892, 7337.297297, 7575.135135, 7872.432432, 8490.810811, 9109.189189,
    9572.972973, 10072.43243, 10631.35135
])
kapazitaet = np.array([
    99.99999999, 98.75000000000001, 98.35227272727275, 98.06818181818186, 97.27272727272731,
    96.59090909090914, 96.1363636363637, 95.0, 94.26136363636373, 93.52272727, 93.01136364,
    92.61363636, 92.27272727, 91.93181818, 91.59090909, 91.13636364, 90.73863636, 90.22727273,
    89.94318182, 89.48863636, 89.09090909, 88.63636364, 88.23863636, 87.78409091, 87.27272727,
    86.93181818, 86.47727273, 86.07954545, 85.39772727, 85.28409091, 84.65909091, 83.92045455,
    83.35227273, 82.72727273, 81.93181818
])

def double_exp_model(x, a1, b1, a2, b2):
    c = 100.0 - a1 - a2
    return a1 * np.exp(-b1 * x) + a2 * np.exp(-b2 * x) + c

def safe_double_exp_model(x, params):
    kap = double_exp_model(x, *params)
    return np.maximum(0, kap)

def inverse_model_solver(z, target_capacity, params):
    return double_exp_model(z, *params) - target_capacity

initial_guesses = [5, 0.01, 5, 0.0001]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    params_double, _ = curve_fit(
        double_exp_model, zyklen, kapazitaet, p0=initial_guesses, maxfev=10000
    )
a1_opt, b1_opt, a2_opt, b2_opt = params_double
c_opt = 100.0 - a1_opt - a2_opt

residuals = kapazitaet - double_exp_model(zyklen, *params_double)
ss_res = np.sum(residuals**2)
ss_tot = np.sum((kapazitaet - np.mean(kapazitaet))**2)
r_squared = 1 - (ss_res / ss_tot)

print(f"  C(z) = {a1_opt:.20f} * e^(-{b1_opt:.20f} * z) + {a2_opt:.20f} * e^(-{b2_opt:.20f} * z) + {c_opt:.20f}\n")