import math
import numpy as np
from params.scenario_config import INITIAL_BATTERY_CAPACITY, EFFICIENCY_BAT, LIFETIME_CYCLES


## Cycle eq ## 
eps = 1e-6
soc_bin_bounds = {
    0: (0.00, 0.25 - eps),
    1: (0.25, 0.50 - eps),
    2: (0.50, 0.75 - eps),
    3: (0.75, 1.00 + eps),
}

SOC_FACTORS = {0: 1.18991, 1: 1.03264, 2: 1.0, 3: 1.56676}



## Capacity Degradation ##
# cal
def cal_capacity_degradation(days: float) -> float:
    return ((100.0 - (
        1.07706235278 * math.exp(-0.0241619820361 * days)
        + 7.64441103659 * math.exp(-0.000736697421096 * days)
        + 91.27852661063
    ))/100) * INITIAL_BATTERY_CAPACITY 

def incremental_cal_capacity_degradation(t_start_days: int, t_end_days: int) -> float:
    return cal_capacity_degradation(t_end_days) - cal_capacity_degradation(t_start_days)


# cycle
def calculate_rest_capacity(cycles_eq_cumsum: float) -> float:
    return (
        (
            4.26384996637378232975 * math.exp(-0.00235433534616526522 * cycles_eq_cumsum)
            + 251.46065636316288305352 * math.exp(-0.00000531056139597996 * cycles_eq_cumsum)
            - 155.72450632953666627145
        ) / 100.0
    ) * INITIAL_BATTERY_CAPACITY


cap_deg_c_rate_factors = {
    1.0: 1.0, 
    0.5: 1.1634
}

cycle_breakpoints = np.linspace(0, LIFETIME_CYCLES*2, 11).tolist()




## Efficiency Degradation ##
# cal
EFFICIENCY_DEGRADATION_CAL_VALUE = (2.714 * 10**(-6) / 100) * EFFICIENCY_BAT * 96# pro tag

# cycle


def calculate_rest_efficiency_bat(cycles_cumsum, factor_crate, day):
    factor = (1.97192 * 10**(-6))  / 100 # pro Cycle
    efficiency_cycl = (EFFICIENCY_BAT - factor*cycles_cumsum * factor_crate) 
    return efficiency_cycl - (EFFICIENCY_DEGRADATION_CAL_VALUE*day)


eff_deg_c_rate_factors = {
    1.0: 1.0,
    1/2: 2.9853,
    1/3: 3.6226,
}



