# Herleitung der Alterungsparameter

Hilfsskripte, mit denen die Parameter in `config_degradation.py` und `params/` bestimmt wurden. Sie sind für das Modell selbst nicht nötig.

| Skript | Zweck |
|---|---|
| `expon-abling-kap-tage-genauer.py` | Passt eine Exponentialfunktion an die kalendarische Kapazitätsalterung über die Zeit an (Koeffizienten in `cal_capacity_degradation`) |
| `expon-ablink-kap-zyklen-genauer.py` | Dasselbe für die zyklische Kapazitätsalterung über die Zyklenzahl |
| `zielzyklenrechner.py` | Berechnet je C-Rate die Zyklenzahl bis 80 % Restkapazität aus kalendarischer und zyklischer Alterung (`LIFETIME_CYCLES`) |
| `innenwiderstand-effizienz.py` | Zusammenhang zwischen steigendem Innenwiderstand und Wirkungsgrad |
| `fatpackrainflow.py` | Rainflow-Zählung des Ladezustands aus einer Ergebnis-Zeitreihe zur Kontrolle der Alterung. Aufruf: `python fatpackrainflow.py <zeitreihe.csv>` |

Zusätzlich benötigte Pakete: `scipy`, `fatpack`, `rainflow` (siehe `requirements.txt`).
