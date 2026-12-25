import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Color Palette as per user specifications
MIDNIGHT = '#2C361D'  # Deep forest green (background)
RUST = '#965132'      # Muted terracotta (accent / danger)
SAND = '#CDB694'      # Warm sand (primary text / structures)
SAGE = '#97916D'      # Dusty sage (secondary / neutral)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'

# -------------------------------------------------------------
# 1. CHART 1: WHAT NASA SAW (Misleading - Only Damaged Flights)
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.5, 5.0), facecolor=MIDNIGHT)
ax.set_facecolor(MIDNIGHT)

damaged_temps = [53, 57, 58, 63, 70, 70, 75]
damaged_incidents = [3, 1, 1, 1, 1, 2, 2]

# Scatter plot of only 7 flights
ax.scatter(damaged_temps, damaged_incidents, color=RUST, s=180, edgecolor=SAGE, linewidth=2, zorder=4, label='Damaged Launches (n=7)')

# Weak / flat slope fit
m, b = np.polyfit(damaged_temps, damaged_incidents, 1)
x_vals = np.linspace(48, 82, 50)
ax.plot(x_vals, m*x_vals + b, color=SAGE, linestyle='--', linewidth=2.2, label=f'Apparent Flat Slope (m = {m:.3f})', zorder=3)

# Titles and Axis
ax.set_title('WHAT NASA SAW: Only 7 Damaged Launches Plotted', color=SAND, fontsize=14, fontweight='bold', pad=14)
ax.set_xlabel('Calculated Joint Temperature (°F)', color=SAND, fontsize=11, labelpad=8)
ax.set_ylabel('O-Ring Distress Incidents', color=SAND, fontsize=11, labelpad=8)

ax.set_xlim(45, 85)
ax.set_ylim(-0.5, 4.2)
ax.grid(True, color=SAGE, alpha=0.25, linestyle=':')

ax.tick_params(colors=SAND, labelsize=10)
for spine in ax.spines.values():
    spine.set_color(SAND)
    spine.set_linewidth(1.2)

ax.legend(facecolor=MIDNIGHT, edgecolor=SAND, labelcolor=SAND, loc='upper right', fontsize=10)

# Callout banner
ax.text(66, 3.4, "FATAL ILLUSION:\nDamage appears at 53°F and 75°F.\nNASA concluded: 'No temperature effect.'", 
        color=SAND, fontsize=10, 
        bbox=dict(boxstyle='round,pad=0.6', facecolor=RUST, edgecolor=SAGE, linewidth=1.5), 
        ha='center', weight='bold')

plt.tight_layout()
plt.savefig('d:/github-drive/fast-data-science/dav/chart1_misleading.png', dpi=220, facecolor=fig.get_facecolor())
plt.close()
print("Chart 1 created: chart1_misleading.png")


# -------------------------------------------------------------
# 2. CHART 2: THE COMPLETE PICTURE (Tufte's Reconstruction)
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.5, 5.0), facecolor=MIDNIGHT)
ax.set_facecolor(MIDNIGHT)

# All 24 launches prior to Challenger
zero_temps = [66, 67, 67, 67, 68, 69, 70, 70, 72, 73, 75, 76, 76, 78, 79, 80, 81]
zero_incidents = [0] * len(zero_temps)

# Plot zero-damage flights
ax.scatter(zero_temps, zero_incidents, color=SAGE, s=140, edgecolor=SAND, linewidth=1.5, zorder=4, 
           alpha=0.9, label='Zero-Damage Flights (n=17)')

# Plot damaged flights
ax.scatter(damaged_temps, damaged_incidents, color=RUST, s=180, edgecolor=SAND, linewidth=2, zorder=5, 
           label='Flights With Damage (n=7)')

# Logistic / exponential risk curve
x_full = np.linspace(25, 85, 200)
# Model P(damage) based on historic logistic regression (Dalal et al. 1989)
risk_curve = 3.5 / (1 + np.exp(0.18 * (x_full - 60)))
ax.plot(x_full, risk_curve, color=RUST, linestyle='-', linewidth=2.5, zorder=3, label='Damage Risk Curve')

# 29°F Launch Forecast Zone
ax.axvspan(25, 33, color=RUST, alpha=0.18, zorder=1)
ax.axvline(29, color=RUST, linestyle='--', linewidth=2.2, zorder=2)
ax.scatter([29], [3.3], color=RUST, s=240, edgecolor=SAND, linewidth=2.5, zorder=6)

ax.text(29, 3.65, "FORECAST: 29°F\n(Certain Joint Failure)", color=SAND, fontsize=10, fontweight='bold', ha='center',
        bbox=dict(boxstyle='round,pad=0.5', facecolor=RUST, edgecolor=SAND, linewidth=1.5))

ax.set_title('THE COMPLETE PICTURE: All 24 Pre-Challenger Launches', color=SAND, fontsize=14, fontweight='bold', pad=14)
ax.set_xlabel('Calculated Joint Temperature (°F)', color=SAND, fontsize=11, labelpad=8)
ax.set_ylabel('O-Ring Distress Incidents', color=SAND, fontsize=11, labelpad=8)

ax.set_xlim(25, 85)
ax.set_ylim(-0.5, 4.5)
ax.grid(True, color=SAGE, alpha=0.25, linestyle=':')

ax.tick_params(colors=SAND, labelsize=10)
for spine in ax.spines.values():
    spine.set_color(SAND)
    spine.set_linewidth(1.2)

ax.legend(facecolor=MIDNIGHT, edgecolor=SAND, labelcolor=SAND, loc='upper right', fontsize=10)

# Summary insight
ax.text(62, 2.5, "TRUE CONTEXT:\n17 safe flights cluster at warm temps.\nDamage accelerates below 65°F.", 
        color=SAND, fontsize=9.5, 
        bbox=dict(boxstyle='round,pad=0.5', facecolor=MIDNIGHT, edgecolor=SAGE, linewidth=1.5), 
        ha='center')

plt.tight_layout()
plt.savefig('d:/github-drive/fast-data-science/dav/chart2_tufte_solution.png', dpi=220, facecolor=fig.get_facecolor())
plt.close()
print("Chart 2 created: chart2_tufte_solution.png")

