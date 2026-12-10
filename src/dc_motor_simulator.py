from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, CheckButtons, RadioButtons, Slider
import numpy as np


def run_advanced_dc_simulator():
  # Pre-configured Industrial Motor Profiles
  presets = {
      "Lab Motor (24V, 150W)": {
          "Vt": 24.0,
          "Ra": 0.8,
          "La": 0.015,
          "K": 0.15,
          "J": 0.005,
          "B": 0.001,
          "T_max": 4.0,
      },
      "E-Bike Drive (48V, 1.5kW)": {
          "Vt": 48.0,
          "Ra": 0.25,
          "La": 0.008,
          "K": 0.22,
          "J": 0.025,
          "B": 0.004,
          "T_max": 25.0,
      },
      "Industrial Hoist (220V, 5kW)": {
          "Vt": 220.0,
          "Ra": 0.65,
          "La": 0.045,
          "K": 1.15,
          "J": 0.350,
          "B": 0.020,
          "T_max": 90.0,
      },
  }

  state = {
      "preset": "Lab Motor (24V, 150W)",
      "motor_type": "Shunt / Separately Excited",
      "Vt": 24.0,
      "Ra": 0.8,
      "R_starter": 0.0,  # External starter resistance (Ohms)
      "T_load": 1.2,  # Mechanical load torque (Nm)
      "pi_active": False,  # Closed-loop PI speed controller
      "target_rpm": 1200.0,  # PI target speed reference
  }

  # --- STEADY-STATE CALCULATIONS ---
  def compute_steady_state():
    p = presets[state["preset"]]
    Vt = state["Vt"]
    Ra_tot = state["Ra"] + state["R_starter"]
    K = p["K"]
    m_type = state["motor_type"]

    if m_type == "Shunt / Separately Excited":
      Ia_start = Vt / Ra_tot
      T_start = K * Ia_start
      T = np.linspace(0.05, T_start, 250)
      Ia = T / K
      omega = np.maximum(0.0, (Vt - Ia * Ra_tot) / K)
    else:  # Series DC Motor (Phi = c * Ia -> T = K_s * Ia^2)
      K_s = K * 0.25  # Series excitation constant
      Ia_start = Vt / Ra_tot
      T_start = K_s * (Ia_start**2)
      T = np.linspace(0.05, T_start, 250)
      Ia = np.sqrt(T / K_s)
      omega = np.maximum(0.0, (Vt - Ia * Ra_tot) / (K_s * Ia))
      omega = np.minimum(omega, 600.0)  # Overspeed runaway display cap

    rpm = omega * 60.0 / (2.0 * np.pi)
    P_in = Vt * Ia
    P_out = np.maximum(0.0, T * omega - (0.03 * Vt * Ia_start * 0.1))
    eff = np.where(P_in > 0, np.clip((P_out / P_in) * 100.0, 0, 96), 0.0)
    return T, rpm, eff, Ia, T_start

  # --- TRANSIENT (TIME-DOMAIN) SIMULATION ---
  def compute_transient():
    p = presets[state["preset"]]
    Vt_nom = state["Vt"]
    Ra_tot = state["Ra"] + state["R_starter"]
    La = p["La"]
    K = p["K"]
    J = p["J"]
    B = p["B"]
    T_load = state["T_load"]
    m_type = state["motor_type"]
    pi_on = state["pi_active"]
    w_ref = state["target_rpm"] * 2.0 * np.pi / 60.0

    dt = 0.0005  # 0.5 ms time step
    t = np.arange(0, 1.5, dt)
    ia_arr = np.zeros_like(t)
    rpm_arr = np.zeros_like(t)

    ia = 0.0
    w = 0.0
    integral_err = 0.0
    Kp, Ki = 0.35, 4.5  # PI controller gains

    for i in range(len(t)):
      # Apply step load disturbance at t = 0.75 s
      current_T_load = T_load * 0.4 if t[i] < 0.75 else T_load

      if pi_on:
        err = w_ref - w
        integral_err = np.clip(integral_err + err * dt, -50, 50)
        Vt_applied = np.clip(Kp * err + Ki * integral_err, 0, Vt_nom * 1.5)
      else:
        Vt_applied = Vt_nom

      if m_type == "Shunt / Separately Excited":
        Ea = K * w
        Tem = K * ia
      else:
        K_s = K * 0.25
        Ea = K_s * ia * w
        Tem = K_s * (ia**2)

      # Euler numerical integration of electro-mechanical ODEs
      dia = (Vt_applied - Ea - ia * Ra_tot) / La
      dw = (Tem - current_T_load - B * w) / J

      ia = max(0.0, ia + dia * dt)
      w = max(0.0, w + dw * dt)

      ia_arr[i] = ia
      rpm_arr[i] = w * 60.0 / (2.0 * np.pi)

    return t, ia_arr, rpm_arr

  # --- FIGURE & DASHBOARD LAYOUT ---
  fig = plt.figure(figsize=(13.2, 8.2))
  fig.canvas.manager.set_window_title(
      "EEC 3003 - Advanced DC Motor Analysis Cockpit"
  )
  plt.subplots_adjust(
      left=0.25, right=0.96, top=0.90, bottom=0.24, wspace=0.28, hspace=0.32
  )
  fig.suptitle(
      "EEC 3003 - DC Motor Steady-State & Transient Performance Simulator",
      fontsize=13,
      fontweight="bold",
  )

  # 2x2 Subplot Grid
  ax_tn = fig.add_subplot(2, 2, 1)
  ax_eff = fig.add_subplot(2, 2, 3)
  ax_ia_t = fig.add_subplot(2, 2, 2)
  ax_w_t = fig.add_subplot(2, 2, 4)

  T, rpm, eff, _, _ = compute_steady_state()
  t, ia_t, rpm_t = compute_transient()

  (line_tn,) = ax_tn.plot(T, rpm, color="#1f77b4", lw=2.2)
  ax_tn.set_title("Steady-State: Torque - Speed Characteristic", fontsize=10.5)
  ax_tn.set_ylabel("Speed (RPM)")
  ax_tn.grid(True, linestyle="--", alpha=0.5)

  (line_eff,) = ax_eff.plot(T, eff, color="#2ca02c", lw=2.2)
  ax_eff.set_title("Steady-State: Efficiency Curve", fontsize=10.5)
  ax_eff.set_xlabel("Load Torque T (Nm)")
  ax_eff.set_ylabel("Efficiency (%)")
  ax_eff.set_ylim(0, 100)
  ax_eff.grid(True, linestyle="--", alpha=0.5)

  (line_iat,) = ax_ia_t.plot(t, ia_t, color="#d62728", lw=2.0)
  ax_ia_t.axvline(
      0.75, color="gray", linestyle=":", label="t=0.75s Full-Load Step"
  )
  ax_ia_t.set_title(
      "Transient: Starting & Load Current Ia(t)", fontsize=10.5
  )
  ax_ia_t.set_ylabel("Armature Current (A)")
  ax_ia_t.legend(loc="upper right", fontsize=8.5)
  ax_ia_t.grid(True, linestyle="--", alpha=0.5)

  (line_wt,) = ax_w_t.plot(t, rpm_t, color="#9467bd", lw=2.0)
  ax_w_t.axvline(0.75, color="gray", linestyle=":")
  ax_w_t.set_title("Transient: Speed Response N(t)", fontsize=10.5)
  ax_w_t.set_xlabel("Time t (seconds)")
  ax_w_t.set_ylabel("Speed (RPM)")
  ax_w_t.grid(True, linestyle="--", alpha=0.5)

  # --- LEFT CONTROL PANEL ---
  ax_preset = plt.axes([0.02, 0.68, 0.18, 0.19], facecolor="#f4f6f8")
  ax_preset.set_title("1. Motor Preset Profile", fontsize=9.5, fontweight="bold")
  radio_preset = RadioButtons(ax_preset, list(presets.keys()))

  ax_type = plt.axes([0.02, 0.49, 0.18, 0.14], facecolor="#f4f6f8")
  ax_type.set_title("2. Excitation Topology", fontsize=9.5, fontweight="bold")
  radio_type = RadioButtons(
      ax_type, ["Shunt / Separately Excited", "Series DC Motor"]
  )

  ax_pi = plt.axes([0.02, 0.35, 0.18, 0.09], facecolor="#f4f6f8")
  ax_pi.set_title("3. Speed Regulation", fontsize=9.5, fontweight="bold")
  check_pi = CheckButtons(ax_pi, ["PI Controller Active"], [False])

  ax_save = plt.axes([0.02, 0.24, 0.18, 0.06])
  btn_save = Button(
      ax_save, "Export PNG Plot", color="#e1ecf4", hovercolor="#cce0f0"
  )

  summary_text = fig.text(
      0.02,
      0.04,
      "",
      fontsize=8.8,
      bbox=dict(boxstyle="round", facecolor="#fff8dc", edgecolor="#d4c485"),
  )

  # --- BOTTOM SLIDERS ---
  s_vt = Slider(
      plt.axes([0.34, 0.14, 0.57, 0.025]),
      "Terminal Voltage Vt (V)",
      12.0,
      250.0,
      valinit=state["Vt"],
      valstep=1.0,
  )
  s_rstart = Slider(
      plt.axes([0.34, 0.10, 0.57, 0.025]),
      "Starter Resistance R_st (Ω)",
      0.0,
      10.0,
      valinit=state["R_starter"],
      valstep=0.2,
  )
  s_tload = Slider(
      plt.axes([0.34, 0.06, 0.57, 0.025]),
      "Nominal Load Torque (Nm)",
      0.2,
      80.0,
      valinit=state["T_load"],
      valstep=0.2,
  )
  s_target = Slider(
      plt.axes([0.34, 0.02, 0.57, 0.025]),
      "PI Target Speed (RPM)",
      300.0,
      3500.0,
      valinit=state["target_rpm"],
      valstep=50.0,
  )

  def update_all(val=None):
    state["Vt"] = s_vt.val
    state["R_starter"] = s_rstart.val
    state["T_load"] = s_tload.val
    state["target_rpm"] = s_target.val

    T, rpm, eff, _, T_start = compute_steady_state()
    t, ia_t, rpm_t = compute_transient()

    line_tn.set_data(T, rpm)
    ax_tn.set_xlim(0, max(T) * 1.05)
    ax_tn.set_ylim(0, max(rpm) * 1.15)

    line_eff.set_data(T, eff)
    ax_eff.set_xlim(0, max(T) * 1.05)

    line_iat.set_data(t, ia_t)
    ax_ia_t.set_ylim(0, max(ia_t) * 1.15 + 1)

    line_wt.set_data(t, rpm_t)
    ax_w_t.set_ylim(0, max(rpm_t) * 1.15 + 50)

    peak_ia = np.max(ia_t)
    steady_rpm = rpm_t[-1]
    steady_ia = ia_t[-1]
    summary_text.set_text(
        f"ANALYSIS SUMMARY:\n"
        f"• Starting Torque: {T_start:.2f} Nm\n"
        f"• Peak Inrush Current: {peak_ia:.2f} A\n"
        f"• Full-Load Speed: {steady_rpm:.0f} RPM\n"
        f"• Full-Load Current: {steady_ia:.2f} A"
    )
    fig.canvas.draw_idle()

  def on_preset_change(label):
    state["preset"] = label
    p = presets[label]
    state["Ra"] = p["Ra"]
    s_vt.set_val(p["Vt"])
    s_tload.set_val(round(p["T_max"] * 0.35, 1))
    update_all()

  def on_type_change(label):
    state["motor_type"] = label
    update_all()

  def on_pi_toggle(label):
    state["pi_active"] = not state["pi_active"]
    update_all()

  def on_save_click(event):
    filename = f"dc_motor_analysis_{datetime.now().strftime('%H%M%S')}.png"
    fig.savefig(filename, dpi=300)
    print(f"Plot exported: {filename}")

  radio_preset.on_clicked(on_preset_change)
  radio_type.on_clicked(on_type_change)
  check_pi.on_clicked(on_pi_toggle)
  btn_save.on_clicked(on_save_click)

  s_vt.on_changed(update_all)
  s_rstart.on_changed(update_all)
  s_tload.on_changed(update_all)
  s_target.on_changed(update_all)

  update_all()
  plt.show()


if __name__ == "__main__":
  run_advanced_dc_simulator()
