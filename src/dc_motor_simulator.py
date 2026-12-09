from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, CheckButtons, RadioButtons, Slider
import numpy as np


def run_advanced_dc_simulator():
  # Hazır Endüstriyel Motor Profilleri
  presets = {
      "Lab Motoru (24V, 150W)": {
          "Vt": 24.0,
          "Ra": 0.8,
          "La": 0.015,
          "K": 0.15,
          "J": 0.005,
          "B": 0.001,
          "T_max": 4.0,
      },
      "E-Bisiklet (48V, 1.5kW)": {
          "Vt": 48.0,
          "Ra": 0.25,
          "La": 0.008,
          "K": 0.22,
          "J": 0.025,
          "B": 0.004,
          "T_max": 25.0,
      },
      "Endüstriyel Vinç (220V, 5kW)": {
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
      "preset": "Lab Motoru (24V, 150W)",
      "motor_type": "Şönt / Serbest Uyartımlı",
      "Vt": 24.0,
      "Ra": 0.8,
      "R_starter": 0.0,  # Yol verme direnci (Ohm)
      "T_load": 1.2,  # Yük torku (Nm)
      "pi_active": False,  # Kapalı çevrim PI hız kontrolcüsü
      "target_rpm": 1200.0,  # PI hedef devri
  }

  # --- KARARLI HAL (STEADY-STATE) HESAPLAMALARI ---
  def compute_steady_state():
    p = presets[state["preset"]]
    Vt = state["Vt"]
    Ra_tot = state["Ra"] + state["R_starter"]
    K = p["K"]
    m_type = state["motor_type"]

    if m_type == "Şönt / Serbest Uyartımlı":
      Ia_start = Vt / Ra_tot
      T_start = K * Ia_start
      T = np.linspace(0.05, T_start, 250)
      Ia = T / K
      omega = np.maximum(0.0, (Vt - Ia * Ra_tot) / K)
    else:  # Seri DC Motor (Phi = c * Ia -> T = K_s * Ia^2)
      K_s = K * 0.25  # Seri uyartım sabiti
      Ia_start = Vt / Ra_tot
      T_start = K_s * (Ia_start**2)
      T = np.linspace(0.05, T_start, 250)
      Ia = np.sqrt(T / K_s)
      omega = np.maximum(0.0, (Vt - Ia * Ra_tot) / (K_s * Ia))
      omega = np.minimum(omega, 600.0)  # Boşta aşırı hızlanma grafik sınırı

    rpm = omega * 60.0 / (2.0 * np.pi)
    P_in = Vt * Ia
    P_out = np.maximum(0.0, T * omega - (0.03 * Vt * Ia_start * 0.1))
    eff = np.where(P_in > 0, np.clip((P_out / P_in) * 100.0, 0, 96), 0.0)
    return T, rpm, eff, Ia, T_start

  # --- GEÇİCİ HAL (TRANSIENT - ZAMAN DOMAIN) SİMÜLASYONU ---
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

    dt = 0.0005  # 0.5 ms adım
    t = np.arange(0, 1.5, dt)
    ia_arr = np.zeros_like(t)
    rpm_arr = np.zeros_like(t)
    vt_arr = np.zeros_like(t)

    ia = 0.0
    w = 0.0
    integral_err = 0.0
    Kp, Ki = 0.35, 4.5  # PI Kontrolcü kazançları

    for i in range(len(t)):
      # t = 0.75 saniyede ani yük darbesi (step load) uygula
      current_T_load = T_load * 0.4 if t[i] < 0.75 else T_load

      if pi_on:
        err = w_ref - w
        integral_err = np.clip(integral_err + err * dt, -50, 50)
        Vt_applied = np.clip(Kp * err + Ki * integral_err, 0, Vt_nom * 1.5)
      else:
        Vt_applied = Vt_nom

      if m_type == "Şönt / Serbest Uyartımlı":
        Ea = K * w
        Tem = K * ia
      else:
        K_s = K * 0.25
        Ea = K_s * ia * w
        Tem = K_s * (ia**2)

      # Diferansiyel denklemlerin Euler integrasyonu
      dia = (Vt_applied - Ea - ia * Ra_tot) / La
      dw = (Tem - current_T_load - B * w) / J

      ia = max(0.0, ia + dia * dt)
      w = max(0.0, w + dw * dt)

      ia_arr[i] = ia
      rpm_arr[i] = w * 60.0 / (2.0 * np.pi)
      vt_arr[i] = Vt_applied

    return t, ia_arr, rpm_arr

  # --- GRAFİK PENCERESİ VE PANEL DÜZENİ ---
  fig = plt.figure(figsize=(13, 8.2))
  fig.canvas.manager.set_window_title(
      "EEC 3003 - Gelişmiş DC Motor Analiz Kokpiti"
  )
  plt.subplots_adjust(
      left=0.24, right=0.96, top=0.90, bottom=0.24, wspace=0.28, hspace=0.32
  )
  fig.suptitle(
      "EEC 3003 - DC Motor Kararlı Hal ve Geçici Hal Performans Simülatörü",
      fontsize=13,
      fontweight="bold",
  )

  # 4 Alt Grafik (2x2 Grid)
  ax_tn = fig.add_subplot(2, 2, 1)  # Tork - Hız
  ax_eff = fig.add_subplot(2, 2, 3)  # Tork - Verim
  ax_ia_t = fig.add_subplot(2, 2, 2)  # Kalkış Akımı Ia(t)
  ax_w_t = fig.add_subplot(2, 2, 4)  # Geçici Hal Devir N(t)

  # İlk hesaplamalar
  T, rpm, eff, _, _ = compute_steady_state()
  t, ia_t, rpm_t = compute_transient()

  (line_tn,) = ax_tn.plot(T, rpm, color="#1f77b4", lw=2.2)
  ax_tn.set_title("Kararlı Hal: Tork - Hız Karakteristiği", fontsize=10.5)
  ax_tn.set_ylabel("Devir (RPM)")
  ax_tn.grid(True, linestyle="--", alpha=0.5)

  (line_eff,) = ax_eff.plot(T, eff, color="#2ca02c", lw=2.2)
  ax_eff.set_title("Kararlı Hal: Verim Eğrisi", fontsize=10.5)
  ax_eff.set_xlabel("Yük Torku T (Nm)")
  ax_eff.set_ylabel("Verim (%)")
  ax_eff.set_ylim(0, 100)
  ax_eff.grid(True, linestyle="--", alpha=0.5)

  (line_iat,) = ax_ia_t.plot(t, ia_t, color="#d62728", lw=2.0)
  ax_ia_t.axvline(
      0.75, color="gray", linestyle=":", label="t=0.75s Tam Yük Darbesi"
  )
  ax_ia_t.set_title(
      "Geçici Hal: Kalkış & Yük Akımı Ia(t)", fontsize=10.5
  )
  ax_ia_t.set_ylabel("Armatür Akımı (A)")
  ax_ia_t.legend(loc="upper right", fontsize=8.5)
  ax_ia_t.grid(True, linestyle="--", alpha=0.5)

  (line_wt,) = ax_w_t.plot(t, rpm_t, color="#9467bd", lw=2.0)
  ax_w_t.axvline(0.75, color="gray", linestyle=":")
  ax_w_t.set_title("Geçici Hal: Devir Tepkisi N(t)", fontsize=10.5)
  ax_w_t.set_xlabel("Zaman t (saniye)")
  ax_w_t.set_ylabel("Devir (RPM)")
  ax_w_t.grid(True, linestyle="--", alpha=0.5)

  # --- SOL KONTROL PANELİ (RADIO & CHECKBOX & BUTON) ---
  ax_preset = plt.axes([0.02, 0.68, 0.17, 0.19], facecolor="#f4f6f8")
  ax_preset.set_title("1. Hazır Motor Profili", fontsize=9.5, fontweight="bold")
  radio_preset = RadioButtons(ax_preset, list(presets.keys()))

  ax_type = plt.axes([0.02, 0.49, 0.17, 0.14], facecolor="#f4f6f8")
  ax_type.set_title("2. Motor Uyartım Tipi", fontsize=9.5, fontweight="bold")
  radio_type = RadioButtons(
      ax_type, ["Şönt / Serbest Uyartımlı", "Seri DC Motor"]
  )

  ax_pi = plt.axes([0.02, 0.35, 0.17, 0.09], facecolor="#f4f6f8")
  ax_pi.set_title("3. Hız Regülasyonu", fontsize=9.5, fontweight="bold")
  check_pi = CheckButtons(ax_pi, ["PI Kontrolcü Aktif"], [False])

  ax_save = plt.axes([0.02, 0.24, 0.17, 0.06])
  btn_save = Button(
      ax_save,
      "Grafiği PNG Kaydet",
      color="#e1ecf4",
      hovercolor="#cce0f0",
  )

  # Özet Metin Kutusu
  summary_text = fig.text(
      0.02,
      0.04,
      "",
      fontsize=8.8,
      bbox=dict(boxstyle="round", facecolor="#fff8dc", edgecolor="#d4c485"),
  )

  # --- ALT SÜRGÜLER (SLIDERS) ---
  s_vt = Slider(
      plt.axes([0.33, 0.14, 0.58, 0.025]),
      "Terminal Gerilimi Vt (V)",
      12.0,
      250.0,
      valinit=state["Vt"],
      valstep=1.0,
  )
  s_rstart = Slider(
      plt.axes([0.33, 0.10, 0.58, 0.025]),
      "Yol Verme Direnci R_st (Ω)",
      0.0,
      10.0,
      valinit=state["R_starter"],
      valstep=0.2,
  )
  s_tload = Slider(
      plt.axes([0.33, 0.06, 0.58, 0.025]),
      "Nominal Yük Torku (Nm)",
      0.2,
      80.0,
      valinit=state["T_load"],
      valstep=0.2,
  )
  s_target = Slider(
      plt.axes([0.33, 0.02, 0.58, 0.025]),
      "PI Hedef Devir (RPM)",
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
        f"ANALİZ ÖZETİ:\n"
        f"• Kalkış Torku: {T_start:.2f} Nm\n"
        f"• Maks. Kalkış Akımı: {peak_ia:.2f} A\n"
        f"• Tam Yük Devri: {steady_rpm:.0f} RPM\n"
        f"• Tam Yük Akımı: {steady_ia:.2f} A"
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
    filename = f"dc_motor_analiz_{datetime.now().strftime('%H%M%S')}.png"
    fig.savefig(filename, dpi=300)
    print(f"Grafik kaydedildi: {filename}")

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
