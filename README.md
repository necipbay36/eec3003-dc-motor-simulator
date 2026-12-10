# EEC 3003 - Advanced DC Motor Steady-State & Transient Simulator

![DC Motor Analysis Cockpit](dc_motor_analiz_212748.png)

An interactive Python simulation cockpit developed for the **EEC 3003 Electric Machines and Transformers** course. The tool analyzes both the **steady-state** characteristics and **time-domain transient** dynamics of DC motors under various excitation topologies and load disturbances.

## Key Features
- **Excitation Topology Comparison:** Side-by-side analysis of **Shunt / Separately Excited** ($T \propto I_a$) and **Series** ($T \propto I_a^2$) DC motor Torque-Speed ($N-T$) and Efficiency ($\eta$) curves.
- **Time-Domain Transient Simulation:** Numerical Euler integration of coupled electrical ($V_t = E_a + I_a R_a + L_a \frac{dI_a}{dt}$) and mechanical ($J \frac{d\omega}{dt} = T_{em} - T_{load} - B\omega$) differential equations to capture starting inrush current $I_a(t)$ and speed response $N(t)$.
- **Starter Resistance ($R_{st}$) Limiter:** Demonstrates inrush current suppression during motor startup using external series resistance.
- **Closed-Loop PI Speed Controller:** Compensates for sudden step-load disturbances ($t = 0.75\text{ s}$) by dynamically regulating terminal voltage $V_t$ to hold target RPM.
- **Industrial Motor Presets:** Pre-configured parameters for a Lab Motor (24V, 150W), E-Bike Traction Drive (48V, 1.5kW), and Industrial Hoist Series Motor (220V, 5kW).

## Installation & Usage
1. Install dependencies:
```bash
pip install numpy matplotlib
