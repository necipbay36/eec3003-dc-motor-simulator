import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, CheckButtons, Button
from datetime import datetime

# Industrial & Laboratory DC Motor Preset Profiles
MOTOR_PROFILES = {
    "Lab Motor (24V, 150W)": {
        "Vt": 24.0, "Ra": 0.80, "La": 0.015, "K": 0.15, "J": 0.005, "B": 0.001,
        "Vt_max": 48.0, "TL_nom": 1.2, "TL_max": 5.0
    },
    "E-Bike Drive (48V, 1.5kW)": {
        "Vt": 48.0, "Ra": 0.25, "La": 0.008, "K": 0.22, "J": 0.025, "B": 0.004,
        "Vt_max": 96.0, "TL_nom": 12.0, "TL_max": 45.0
    },
    "Industrial Hoist (220V, 5kW)": {
        "Vt": 220.0, "Ra": 0.65, "La": 0.045, "K": 1.15, "J": 0.350, "B": 0.020,
        "Vt_max": 300.0, "TL_nom": 140.0, "TL_max": 420.0
    }
}

class DCMotorSimulator:
    def __init__(self):
        self.profile_name = "Lab Motor (24V, 150W)"
        self.topology = "Shunt / Separately Excited"
        self.pi_enabled = False

        self.fig = plt.figure(figsize=(14, 7.5))
        self.fig.canvas.manager.set_window_title(
            "EEE 3003 - Advanced DC Motor Analysis Cockpit (Section 3 - Group 3)"
        )
        self.fig.suptitle(
            "EEE 3003 - DC Motor Steady-State & Transient Performance Simulator",
            fontsize=14, fontweight="bold", y=0.96
        )

        # 2x2 Visualization Grid
        self.ax_nt = self.fig.add_axes([0.24, 0.56, 0.31, 0.31])
        self.ax_ia = self.fig.add_axes([0.64, 0.56, 0.31, 0.31])
        self.ax_eff = self.fig.add_axes([0.24, 0.17, 0.31, 0.31])
        self.ax_rpm = self.fig.add_axes([0.64, 0.17, 0.31, 0.31])

        self._build_controls()
        self.update(None)

    def _build_controls(self):
        bg_color = "#f2f5f9"

        # 1. Motor Preset Profile
        self.fig.text(0.035, 0.87, "1. Motor Preset Profile", fontweight="bold", fontsize=10)
        ax_prof = self.fig.add_axes([0.015, 0.67, 0.175, 0.18], facecolor=bg_color)
        self.radio_prof = RadioButtons(ax_prof, list(MOTOR_PROFILES.keys()), active=0)
        self.radio_prof.on_clicked(self.on_profile_change)

        # 2. Excitation Topology
        self.fig.text(0.035, 0.63, "2. Excitation Topology", fontweight="bold", fontsize=10)
        ax_topo = self.fig.add_axes([0.015, 0.48, 0.175, 0.13], facecolor=bg_color)
        self.radio_topo = RadioButtons(
            ax_topo, ["Shunt / Separately Excited", "Series DC Motor"], active=0
        )
        self.radio_topo.on_clicked(self.update)

        # 3. Speed Regulation
        self.fig.text(0.035, 0.44, "3. Speed Regulation", fontweight="bold", fontsize=10)
        ax_pi = self.fig.add_axes([0.015, 0.35, 0.175, 0.07], facecolor=bg_color)
        self.check_pi = CheckButtons(ax_pi, ["PI Controller Active"], [False])
        self.check_pi.on_clicked(self.on_pi_toggle)

        # Export PNG Button
        ax_btn = self.fig.add_axes([0.015, 0.23, 0.175, 0.06])
        self.btn_export = Button(ax_btn, "Export PNG Plot", color="#e3edf7", hovercolor="#cde0f5")
        self.btn_export.on_clicked(self.export_png)

        # Analysis Summary Box (Bottom Left)
        self.summary_text = self.fig.text(
            0.015, 0.025, "", fontsize=8.8, family="monospace",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="#fff9db", edgecolor="#d4b106", alpha=0.95)
        )

        # Bottom Sliders
        p = MOTOR_PROFILES[self.profile_name]
        ax_vt = self.fig.add_axes([0.33, 0.105, 0.56, 0.022])
        ax_rst = self.fig.add_axes([0.33, 0.075, 0.56, 0.022])
        ax_tl = self.fig.add_axes([0.33, 0.045, 0.56, 0.022])
        ax_ref = self.fig.add_axes([0.33, 0.015, 0.56, 0.022])

        self.s_vt = Slider(ax_vt, "Terminal Voltage Vt (V)", 0.0, p["Vt_max"], valinit=p["Vt"], valstep=0.5)
        self.s_rst = Slider(ax_rst, "Starter Resistance R_st (Ω)", 0.0, 10.0, valinit=0.0, valstep=0.1)
        self.s_tl = Slider(ax_tl, "Nominal Load Torque (Nm)", 0.0, p["TL_max"], valinit=p["TL_nom"], valstep=0.05)
        self.s_ref = Slider(ax_ref, "PI Target Speed (RPM)", 100.0, 3500.0, valinit=1200.0, valstep=25.0)

        for s in (self.s_vt, self.s_rst, self.s_tl, self.s_ref):
            s.on_changed(self.update)

    def on_profile_change(self, label):
        self.profile_name = label
        p = MOTOR_PROFILES[label]

        self.s_vt.valmax = p["Vt_max"]
        self.s_vt.ax.set_xlim(0.0, p["Vt_max"])
        self.s_vt.set_val(p["Vt"])

        self.s_tl.valmax = p["TL_max"]
        self.s_tl.ax.set_xlim(0.0, p["TL_max"])
        self.s_tl.set_val(p["TL_nom"])

        self.s_rst.set_val(0.0)
        self.update(None)

    def on_pi_toggle(self, label):
        self.pi_enabled = not self.pi_enabled
        self.update(None)

    def export_png(self, event):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"dc_motor_sim_{ts}.png"
        self.fig.savefig(fname, dpi=300)
        print(f"[EXPORT] Saved high-resolution plot: {fname}")

    def simulate_transient(self, Vt, Ra_tot, La, K, J, B, TL_nom, is_series, pi_on, target_rpm):
        dt = 0.0005
        t = np.arange(0.0, 1.5, dt)
        ia_arr = np.zeros_like(t)
        rpm_arr = np.zeros_like(t)

        ia, w, int_err = 0.0, 0.0, 0.0
        Ks = K * 0.25
        w_ref = target_rpm * 2.0 * np.pi / 60.0
        Kp = 0.35 * (Vt / 24.0)
        Ki = 4.50 * (Vt / 24.0)

        for i in range(len(t)):
            cur_TL = 0.4 * TL_nom if t[i] < 0.75 else TL_nom

            if pi_on:
                err = w_ref - w
                int_err = np.clip(int_err + err * dt, -50.0, 50.0)
                V_app = np.clip(Kp * err + Ki * int_err, 0.0, Vt * 1.5)
            else:
                V_app = Vt

            if is_series:
                Ea = Ks * ia * w
                Tem = Ks * (ia ** 2)
            else:
                Ea = K * w
                Tem = K * ia

            dia = (V_app - Ea - ia * Ra_tot) / La
            dw = (Tem - cur_TL - B * w) / J

            ia = max(0.0, ia + dia * dt)
            w = max(0.0, w + dw * dt)

            ia_arr[i] = ia
            rpm_arr[i] = w * 60.0 / (2.0 * np.pi)

        return t, ia_arr, rpm_arr

    def update(self, val):
        p = MOTOR_PROFILES[self.profile_name]
        Vt = self.s_vt.val
        R_st = self.s_rst.val
        TL_op = self.s_tl.val
        target_rpm = self.s_ref.val
        is_series = (self.radio_topo.value_selected == "Series DC Motor")

        Ra = p["Ra"]
        La = p["La"]
        K = p["K"]
        J = p["J"]
        B = p["B"]
        Ra_tot = Ra + R_st
        Ks = K * 0.25

        # Locked-rotor theoretical starting current & torque
        Ia_start = Vt / Ra_tot if Ra_tot > 0 else 0.0
        T_stall = (Ks * (Ia_start ** 2)) if is_series else (K * Ia_start)

        # Steady-state curves across 250 samples
        T_max_plot = max(T_stall, TL_op * 1.15, 0.5)
        T_vec = np.linspace(0.02, T_max_plot, 250)

        if is_series:
            Ia_vec = np.sqrt(T_vec / Ks)
            w_vec = np.clip((Vt - Ia_vec * Ra_tot) / (Ks * Ia_vec), 0.0, 600.0)
        else:
            Ia_vec = T_vec / K
            w_vec = np.maximum(0.0, (Vt - Ia_vec * Ra_tot) / K)

        rpm_vec = w_vec * 60.0 / (2.0 * np.pi)
        Pin_vec = Vt * Ia_vec
        Pout_vec = T_vec * w_vec
        eff_vec = np.where(Pin_vec > 1e-6, (Pout_vec / Pin_vec) * 100.0, 0.0)

        # Steady-state operating point at selected Nominal Load Torque (TL_op)
        if TL_op <= 0.0:
            Ia_op = 0.0
            w_op = (Vt / K) if not is_series else 600.0
            eff_str = "N/A (No-Load)"
        elif TL_op >= T_stall:
            Ia_op = Ia_start
            w_op = 0.0
            eff_str = "0.0 % (Stall)"
        else:
            if is_series:
                Ia_op = np.sqrt(TL_op / Ks)
                w_op = np.clip((Vt - Ia_op * Ra_tot) / (Ks * Ia_op), 0.0, 600.0)
            else:
                Ia_op = TL_op / K
                w_op = max(0.0, (Vt - Ia_op * Ra_tot) / K)
            Pin_op = Vt * Ia_op
            Pout_op = TL_op * w_op
            eff_op = (Pout_op / Pin_op) * 100.0 if Pin_op > 1e-6 else 0.0
            eff_str = f"{eff_op:.1f} %"

        rpm_op = w_op * 60.0 / (2.0 * np.pi)

        # Transient ODE simulation
        t, ia_t, rpm_t = self.simulate_transient(
            Vt, Ra_tot, La, K, J, B, TL_op, is_series, self.pi_enabled, target_rpm
        )
        peak_inrush = np.max(ia_t)

        # Plot 1: Speed vs Torque
        self.ax_nt.clear()
        self.ax_nt.plot(T_vec, rpm_vec, color="#1f77b4", lw=2.2)
        if TL_op <= T_max_plot:
            self.ax_nt.plot(TL_op, rpm_op, "ro", markersize=6, label="Operating Point")
        self.ax_nt.set_title("Steady-State: Torque - Speed Characteristic", fontsize=10, fontweight="bold")
        self.ax_nt.set_ylabel("Speed (RPM)")
        self.ax_nt.set_ylim(bottom=0)
        self.ax_nt.grid(True, linestyle="--", alpha=0.5)

        # Plot 2: Efficiency vs Torque
        self.ax_eff.clear()
        self.ax_eff.plot(T_vec, eff_vec, color="#2ca02c", lw=2.2)
        if 0.0 < TL_op <= T_max_plot:
            eff_dot = 0.0 if TL_op >= T_stall else float(eff_str.split()[0])
            self.ax_eff.plot(TL_op, eff_dot, "ro", markersize=6)
        self.ax_eff.set_title("Steady-State: Efficiency Curve", fontsize=10, fontweight="bold")
        self.ax_eff.set_xlabel("Load Torque T (Nm)")
        self.ax_eff.set_ylabel("Efficiency (%)")
        self.ax_eff.set_ylim(0, 100)
        self.ax_eff.grid(True, linestyle="--", alpha=0.5)

        # Plot 3: Transient Current
        self.ax_ia.clear()
        self.ax_ia.plot(t, ia_t, color="#d62728", lw=2.0)
        self.ax_ia.axvline(0.75, color="gray", linestyle=":", label="t=0.75s Full-Load Step")
        self.ax_ia.set_title("Transient: Starting & Load Current Ia(t)", fontsize=10, fontweight="bold")
        self.ax_ia.set_ylabel("Armature Current (A)")
        self.ax_ia.set_ylim(bottom=0)
        self.ax_ia.grid(True, linestyle="--", alpha=0.5)
        self.ax_ia.legend(loc="upper right", fontsize=8)

        # Plot 4: Transient Speed
        self.ax_rpm.clear()
        self.ax_rpm.plot(t, rpm_t, color="#9467bd", lw=2.0)
        self.ax_rpm.axvline(0.75, color="gray", linestyle=":")
        self.ax_rpm.set_title("Transient: Speed Response N(t)", fontsize=10, fontweight="bold")
        self.ax_rpm.set_xlabel("Time t (seconds)")
        self.ax_rpm.set_ylabel("Speed (RPM)")
        self.ax_rpm.set_ylim(bottom=0)
        self.ax_rpm.grid(True, linestyle="--", alpha=0.5)

        # Update Analysis Summary Box
        summary = (
            f"ANALYSIS SUMMARY:\n"
            f"• Starting Torque: {T_stall:.2f} Nm\n"
            f"• Peak Inrush Current: {peak_inrush:.2f} A\n"
            f"• Full-Load Speed: {rpm_op:.0f} RPM\n"
            f"• Full-Load Current: {Ia_op:.2f} A\n"
            f"• Full-Load Efficiency: {eff_str}"
        )
        self.summary_text.set_text(summary)
        self.fig.canvas.draw_idle()

if __name__ == "__main__":
    sim = DCMotorSimulator()
    plt.show()
