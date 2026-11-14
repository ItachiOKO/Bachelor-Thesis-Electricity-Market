import numpy as np
from scipy.optimize import root_scalar

CYCLES_PER_DAY_C1     = 1.77
CYCLES_PER_DAY_C0_5   = 1.77
CYCLES_PER_DAY_C1_3   = 0.9719

TARGET_TOTAL_LOSS = 20.0

def q_bat_loss_t(t):
    return 100 - (1.07706235277959394558 * np.exp(-0.02416198203609817505 * t) + \
                  7.64441103659004639326 * np.exp(-0.00073669742109649787 * t) + \
                  91.27852661063036521227)

def q_bat_loss_z_c1(z):
    return 100 - (4.26384996637378232975 * np.exp(-0.00235433534616526522 * z) + \
                  251.46065636316288305352 * np.exp(-0.00000531056139597996 * z) - \
                  155.72450632953666627145)

def q_bat_loss_z_c_other(z):
    base_loss = 100 - (4.26384996637378232975 * np.exp(-0.00235433534616526522 * z) + \
                       251.46065636316288305352 * np.exp(-0.00000531056139597996 * z) - \
                       155.72450632953666627145)
    return base_loss / 1.1634


def solve_for_scenario(scenario_name, cycles_per_day, cyclic_loss_func):
    print(f"--- Berechnung für: {scenario_name} ({cycles_per_day} Zyklen/Tag) ---")

    if cycles_per_day <= 0:
        print("Anzahl der Zyklen pro Tag muss positiv sein. Berechnung übersprungen.\n")
        return

    def total_loss_equation(t):
        z = cycles_per_day * t
        total_loss = q_bat_loss_t(t) + cyclic_loss_func(z)
        return total_loss - TARGET_TOTAL_LOSS

    try:
        solution = root_scalar(total_loss_equation, bracket=[1, 30000], method='brentq')
        
        t_days = solution.root
        z_cycles = cycles_per_day * t_days
        
        cal_loss = q_bat_loss_t(t_days)
        cyc_loss = cyclic_loss_func(z_cycles)
        
        print(f"Ziel von {TARGET_TOTAL_LOSS:.1f} % Gesamtverlust erreicht nach:")
        print(f"✅ Tag: {t_days:.0f}")
        print(f"✅ Zyklus: {z_cycles:.0f}")
        print("\nAufteilung der Verluste:")
        print(f"   Kalendarisch: {cal_loss:.2f} %")
        print(f"   Zyklisch:     {cyc_loss:.2f} %")
        print(f"   Kontrollsumme:  {cal_loss + cyc_loss:.2f} %\n")

    except ValueError:
        pass


if __name__ == "__main__":
    solve_for_scenario("C-Wert = 1", CYCLES_PER_DAY_C1, q_bat_loss_z_c1)
    solve_for_scenario("C-Wert = 0,5", CYCLES_PER_DAY_C0_5, q_bat_loss_z_c_other)
    solve_for_scenario("C-Wert = 1/3", CYCLES_PER_DAY_C1_3, q_bat_loss_z_c_other)