# EEE 3003 — Interactive DC Motor Performance Simulator

**Muğla Sıtkı Koçman University — Faculty of Engineering**  
**Department of Electrical and Electronics Engineering**  
**Course:** EEE 3003 — Electromechanical Energy Conversion (Section 3)  
**Group:** Group 3 (3rd Year Undergraduate)  
**Instructor:** Dr. Öğr. Üyesi Rıdvan Keskin  

### Project Links & Deliverables
* **GitHub Repository:** [https://github.com/necipbay36/eec3003-dc-motor-simulator](https://github.com/necipbay36/eec3003-dc-motor-simulator)
* **YouTube Demonstration Video:** [Watch Simulator Demo on YouTube](https://www.youtube.com/watch?v=idf7i8_R92A)
* **Technical Project Report:** [`EEE3003_Section3_Group3_DC_Motor_Simulator_Report.pdf`](./EEE3003_Section3_Group3_DC_Motor_Simulator_Report.pdf)

---

## Project Group Members (Group 3 — Section 3)

| Student Number | Name and Surname |
| :--- | :--- |
| 230702053 | Yahya Turgut Akkaş |
| 230702024 | Necip Bay |
| 230702041 | Numan Bilgin Seçilmiş |

---

## Overview & Key Features
This repository contains a Python 3.13 interactive desktop cockpit (`src/dc_motor_simulator.py`) built with NumPy and Matplotlib Widgets for analyzing both **steady-state** and **time-domain transient** performance of Direct Current (DC) motors.

* **Excitation Topologies:** Switch in real time between **Shunt / Separately Excited** ($\Phi = \text{const}$) and **Series DC Motor** ($\Phi \propto I_a$) models.
* **Industrial Motor Presets:** Includes validated parameter profiles for **Lab Motor (24V, 150W)**, **E-Bike Drive (48V, 1.5kW)**, and **Industrial Hoist (220V, 5kW)**.
* **Transient ODE Solver:** Solves coupled electro-mechanical differential equations via Euler integration ($\Delta t = 0.5\text{ ms}$, $3{,}000$ steps over $1.5\text{ s}$) to capture starting inrush current and step-load disturbances at $t = 0.75\text{ s}$.
* **Protection & Speed Control:** Evaluate starting inrush current suppression using external **Starter Resistance ($R_{st}$)** and zero-droop speed regulation using a **Closed-Loop PI Speed Controller** with anti-windup clamping.
* **Live Analysis Summary & Export:** Displays theoretical starting torque, peak inrush current, full-load speed, full-load armature current, and full-load conversion efficiency ($\eta$), with one-click **300-DPI PNG** plot export.

![DC Motor Simulator Preview](./dc_motor_sim_20261211_205939.png)

---

## Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/necipbay36/eec3003-dc-motor-simulator.git](https://github.com/necipbay36/eec3003-dc-motor-simulator.git)
   cd eec3003-dc-motor-simulator
