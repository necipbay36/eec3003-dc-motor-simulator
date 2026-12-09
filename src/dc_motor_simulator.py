import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import numpy as np


def simulate_dc_motor():
  # Başlangıç Motor Parametreleri (Serbest Uyartımlı / Şönt DC Motor)
  Vt_init = 24.0  # Terminal Gerilimi (V)
  Ra_init = 0.8  # Armatür Direnci (Ohm)
  K_phi_init = 0.15  # Motor Sabiti K*Phi (V.s/rad)
  P_rot = 15.0  # Sabit Kayıplar: Sürtünme + Vantilasyon + Demir (W)
  T_load_init = 1.5  # Seçili Yük Torku (Nm)

  def calculate_curves(Vt, Ra, K_phi):
    # Kalkış (durma) torku: omega = 0 iken Ia = Vt / Ra
    Ia_start = Vt / Ra
    T_start = K_phi * Ia_start

    # 0'dan kalkış torkuna kadar 200 nokta oluştur
    T = np.linspace(0.01, T_start, 200)
    Ia = T / K_phi
    omega = (Vt - Ia * Ra) / K_phi  # Açısal hız (rad/s)
    rpm = omega * 60.0 / (2.0 * np.pi)  # Devir sayısı (RPM)

    P_in = Vt * Ia  # Elektriksel giriş gücü (W)
    P_dev = T * omega  # Geliştirilen mekanik güç (W)
    P_out = np.maximum(0, P_dev - P_rot)  # Net mil çıkış gücü (W)

    # Verim (%) hesabı
    eff = np.where(P_in > 0, (P_out / P_in) * 100.0, 0.0)
    return T, rpm, eff, Ia, P_out, T_start

  def get_operating_point(Vt, Ra, K_phi, T_load):
    Ia = T_load / K_phi
    omega = max(0.0, (Vt - Ia * Ra) / K_phi)
    rpm = omega * 60.0 / (2.0 * np.pi)
    Ea = K_phi * omega  # Zıt EMK (V)
    P_in = Vt * Ia
    P_out = max(0.0, T_load * omega - P_rot)
    eff = (P_out / P_in) * 100.0 if P_in > 0 else 0.0
    return rpm, Ia, Ea, P_out, eff

  # Grafik Penceresi ve Düzeni
  fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
  plt.subplots_adjust(left=0.12, bottom=0.28, right=0.92, top=0.90, hspace=0.25)
  fig.suptitle(
      "EEC 3003 - DC Motor Performans Simülatörü",
      fontsize=14,
      fontweight="bold",
  )

  T, rpm, eff, _, _, _ = calculate_curves(Vt_init, Ra_init, K_phi_init)
  op_rpm, op_Ia, op_Ea, op_Pout, op_eff = get_operating_point(
      Vt_init, Ra_init, K_phi_init, T_load_init
  )

  # 1. Grafik: Tork - Hız Karakteristiği
  (line_rpm,) = ax1.plot(
      T, rpm, color="#1f77b4", lw=2.5, label="Tork-Hız Eğrisi (N - T)"
  )
  (point_rpm,) = ax1.plot([T_load_init], [op_rpm], "ro", markersize=8)
  ax1.set_ylabel("Devir Sayısı (RPM)", fontsize=11, fontweight="bold")
  ax1.grid(True, linestyle="--", alpha=0.6)
  ax1.legend(loc="upper right")

  # 2. Grafik: Tork - Verim Karakteristiği
  (line_eff,) = ax2.plot(
      T, eff, color="#2ca02c", lw=2.5, label="Verim Eğrisi (η %)"
  )
  (point_eff,) = ax2.plot([T_load_init], [op_eff], "ro", markersize=8)
  ax2.set_xlabel("Yük Torku T (Nm)", fontsize=11, fontweight="bold")
  ax2.set_ylabel("Verim (%)", fontsize=11, fontweight="bold")
  ax2.set_ylim(0, 100)
  ax2.grid(True, linestyle="--", alpha=0.6)
  ax2.legend(loc="upper right")

  # Canlı Çalışma Noktası Bilgi Kutusu
  info_text = ax1.text(
      0.02,
      0.15,
      f"Çalışma Noktası (T = {T_load_init:.2f} Nm):\n"
      f"Devir: {op_rpm:.1f} RPM | Armatür Akımı (Ia): {op_Ia:.2f} A\n"
      f"Zıt EMK (Ea): {op_Ea:.2f} V | Çıkış Gücü: {op_Pout:.1f} W | Verim:"
      f" %{op_eff:.1f}",
      transform=ax1.transAxes,
      fontsize=9.5,
      bbox=dict(
          boxstyle="round", facecolor="#f8f9fa", edgecolor="#cccccc", alpha=0.9
      ),
  )

  # Sürgü (Slider) Alanları
  ax_vt = plt.axes([0.18, 0.16, 0.65, 0.03])
  ax_ra = plt.axes([0.18, 0.11, 0.65, 0.03])
  ax_kphi = plt.axes([0.18, 0.06, 0.65, 0.03])
  ax_tload = plt.axes([0.18, 0.01, 0.65, 0.03])

  s_vt = Slider(ax_vt, "Gerilim Vt (V)", 12.0, 48.0, valinit=Vt_init, valstep=1.0)
  s_ra = Slider(
      ax_ra, "Armatür Ra (Ω)", 0.2, 3.0, valinit=Ra_init, valstep=0.1
  )
  s_kphi = Slider(
      ax_kphi, "Akı Sabiti KΦ", 0.05, 0.30, valinit=K_phi_init, valstep=0.01
  )
  s_tload = Slider(
      ax_tload, "Yük Torku (Nm)", 0.1, 5.0, valinit=T_load_init, valstep=0.1
  )

  # Sürgüler değiştikçe grafiği güncelleyen fonksiyon
  def update(val):
    Vt = s_vt.val
    Ra = s_ra.val
    K_phi = s_kphi.val
    T_load = s_tload.val

    T, rpm, eff, _, _, T_start = calculate_curves(Vt, Ra, K_phi)

    # Seçilen yük torku kalkış torkunu aşarsa sınırla
    eff_T_load = min(T_load, T_start)
    op_rpm, op_Ia, op_Ea, op_Pout, op_eff = get_operating_point(
        Vt, Ra, K_phi, eff_T_load
    )

    line_rpm.set_xdata(T)
    line_rpm.set_ydata(rpm)
    point_rpm.set_xdata([eff_T_load])
    point_rpm.set_ydata([op_rpm])

    line_eff.set_xdata(T)
    line_eff.set_ydata(eff)
    point_eff.set_xdata([eff_T_load])
    point_eff.set_ydata([op_eff])

    ax1.set_xlim(0, max(5.5, T_start * 1.05))
    ax1.set_ylim(0, max(rpm) * 1.15)

    status = " (MOTOR DURDU - STALL)" if T_load >= T_start else ""
    info_text.set_text(
        f"Çalışma Noktası (T = {eff_T_load:.2f} Nm){status}:\n"
        f"Devir: {op_rpm:.1f} RPM | Armatür Akımı (Ia): {op_Ia:.2f} A\n"
        f"Zıt EMK (Ea): {op_Ea:.2f} V | Çıkış Gücü: {op_Pout:.1f} W | Verim:"
        f" %{op_eff:.1f}"
    )
    fig.canvas.draw_idle()

  s_vt.on_changed(update)
  s_ra.on_changed(update)
  s_kphi.on_changed(update)
  s_tload.on_changed(update)

  plt.show()


if __name__ == "__main__":
  simulate_dc_motor()
