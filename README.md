# EEC 3003 - Gelişmiş DC Motor Performans ve Geçici Hal Simülatörü

![DC Motor Analiz Kokpiti](dc_motor_analiz_212748.png)

Bu proje, **EEC 3003 Elektrik Makineleri ve Transformatörler** dersi kapsamında farklı uyartım tiplerine sahip DC motorların **kararlı hal (steady-state)** ve **geçici hal (transient)** davranışlarını analiz etmek amacıyla Python ile geliştirilmiştir.

## Proje Kapsamı ve Öne Çıkan Özellikler
- **Motor Uyartım Karşılaştırması:** Serbest Uyartımlı / Şönt ve Seri DC motorların Tork-Hız ($N-T$) ve Verim ($\eta$) karakteristikleri.
- **Geçici Hal (Transient) Analizi:** Elektriksel ($V_t = E_a + I_a R_a + L_a \frac{dI_a}{dt}$) ve mekanik ($J \frac{d\omega}{dt} = T_{em} - T_{load} - B\omega$) diferansiyel denklemlerin sayısal çözümü ile kalkış akımı $I_a(t)$ ve devir tepkisi $N(t)$ simülasyonu.
- **Yol Verme Direnci (Starter) Etkisi:** Kalkış anındaki yüksek akım pikinin dış direnç ($R_{st}$) ile sınırlandırılması.
- **Kapalı Çevrim PI Hız Kontrolcüsü:** Ani yük darbeleri ($t = 0.75\text{ s}$) altında terminal gerilimini otomatik ayarlayarak devri hedef referans değerinde sabit tutma.
- **Hazır Endüstriyel Motor Profilleri:** Laboratuvar motoru (24V, 150W), E-Bisiklet çekiş motoru (48V, 1.5kW) ve Endüstriyel Vinç seri motoru (220V, 5kW) ön tanımlı parametreleri.

## Kurulum ve Çalıştırma
1. Gerekli kütüphaneleri yükleyin:
```bash
pip install numpy matplotlib
