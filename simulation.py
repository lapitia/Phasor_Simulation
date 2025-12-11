import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button
from matplotlib.animation import FuncAnimation

# stałe
f = 50  # częstotliwość [Hz]
omega = 2 * np.pi * f  # częstotliwość kątowa

# funkcje obliczające wartości chwilowe
def voltage(t, V_max, phase_offset=0):
    return V_max * np.sin(omega * t + phase_offset)

def current_resistor(t, V_max, R, phase_offset=0):
    return voltage(t, V_max, phase_offset) / R

def current_inductor(t, V_max, L, phase_offset=0):
    return V_max / (omega * L) * np.sin(omega * t + phase_offset - np.pi/2)

def current_capacitor(t, V_max, C, phase_offset=0):
    return V_max * omega * C * np.sin(omega * t + phase_offset + np.pi/2)

def current_RLC(t, V_max, R, L, C, phase_offset=0):
    Z = np.sqrt(R**2 + (omega*L - 1/(omega*C))**2)
    phi = np.arctan2(omega*L - 1/(omega*C), R)
    return (V_max / Z) * np.sin(omega * t + phase_offset - phi)

# wykresy
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
plt.subplots_adjust(bottom=0.35)

# dane początkowe
V_max0 = 10
R0 = 2
L0 = 0.01
C0 = 0.001
phase0_deg = 0
speed0 = 1.0   # 1x

# wektor czasu do przebiegów
t = np.linspace(0, 0.04, 1000)
dt = t[1] - t[0]

# typ obwodu
circuit_type = 'Rezystancyjny R'

# zmienne do animacji
time_phase = 0.0   # faza wynikająca z czasu (omega * t_bieżące)
t_current = 0.0    # aktualny czas
anim_running = True  # flaga start/stop animacji

# osie dla suwaków
ax_V = plt.axes([0.28, 0.25, 0.65, 0.03])
ax_R = plt.axes([0.29, 0.20, 0.65, 0.03])
ax_L = plt.axes([0.29, 0.15, 0.65, 0.03])
ax_C = plt.axes([0.28, 0.10, 0.65, 0.03])
ax_phase = plt.axes([0.28, 0.05, 0.65, 0.03])
ax_speed = plt.axes([0.30, 0.00, 0.65, 0.03])

slider_V = Slider(ax_V, 'Napięcie U [V]', 1, 20, valinit=V_max0)
slider_R = Slider(ax_R, 'Rezystancja R [Ω]', 0.1, 10, valinit=R0)
slider_L = Slider(ax_L, 'Indukcyjność L [H]', 0.001, 0.1, valinit=L0)
slider_C = Slider(ax_C, 'Pojemność C [F]', 0.0001, 0.01, valinit=C0)
slider_phase = Slider(ax_phase, 'Faza napięcia [°]', -180, 180, valinit=phase0_deg)
slider_speed = Slider(ax_speed, 'Prędkość animacji [x]', 0.1, 5.0, valinit=speed0)

# przyciski typu obwodu
ax_radio = plt.axes([0.02, 0.12, 0.15, 0.15])
radio = RadioButtons(ax_radio,
                     ['Rezystancyjny R', 'Cewka L', 'Kondensator C', 'RLC'],
                     active=0)

# przycisk Start/Stop animacji
ax_button = plt.axes([0.02, 0.30, 0.15, 0.05])
button_anim = Button(ax_button, 'Stop')

# przycisk Reset
ax_reset = plt.axes([0.02, 0.04, 0.15, 0.05])
button_reset = Button(ax_reset, 'Reset')


def update(val):
    """Aktualizacja wszystkich wykresów na podstawie suwaków i aktualnego czasu."""
    global circuit_type, time_phase, t_current

    V_max = slider_V.val
    R = slider_R.val
    L = slider_L.val
    C = slider_C.val

    # faza całkowita = faza ze slidera + faza wynikająca z czasu
    phase_slider_rad = np.radians(slider_phase.val)
    phase_total = phase_slider_rad + time_phase

    ax1.clear()
    ax2.clear()

    # obliczenia wskazów dla różnych typów obwodu
    if circuit_type == 'Rezystancyjny R':
        I_angle = phase_total
        I_mag = V_max / R
        U_R_mag = V_max
        U_L_mag = 0
        U_C_mag = 0
    elif circuit_type == 'Cewka L':
        I_angle = phase_total - np.pi/2
        I_mag = V_max / (omega * L)
        U_R_mag = 0
        U_L_mag = V_max
        U_C_mag = 0
    elif circuit_type == 'Kondensator C':
        I_angle = phase_total + np.pi/2
        I_mag = V_max * omega * C
        U_R_mag = 0
        U_L_mag = 0
        U_C_mag = V_max
    else:  # RLC
        Z = np.sqrt(R**2 + (omega*L - 1/(omega*C))**2)
        I_mag = V_max / Z
        phi = np.arctan2(omega*L - 1/(omega*C), R)
        I_angle = phase_total - phi
        U_R_mag = I_mag * R
        U_L_mag = I_mag * omega * L
        U_C_mag = I_mag / (omega * C)

    # okrąg odniesienia dla napięcia
    circle = plt.Circle((0, 0), V_max, color='gray', fill=False,
                        linestyle='--', alpha=0.3)
    ax1.add_artist(circle)

    # wskaz napięcia (U)
    U_x = V_max * np.cos(phase_total)
    U_y = V_max * np.sin(phase_total)
    ax1.arrow(0, 0, U_x, U_y,
              head_width=V_max * 0.05, head_length=V_max * 0.05,
              fc='red', ec='red', linewidth=2, label='U')

    # wskaz prądu (I)
    I_x = I_mag * np.cos(I_angle)
    I_y = I_mag * np.sin(I_angle)
    ax1.arrow(0, 0, I_x, I_y,
              head_width=V_max * 0.05, head_length=V_max * 0.05,
              fc='blue', ec='blue', linewidth=2, label='I')

    # składowe rzeczywista i urojona prądu
    ax1.arrow(0, 0, I_x, 0,
              head_width=V_max * 0.03, head_length=V_max * 0.03,
              fc='lightblue', ec='lightblue',
              linestyle='--', alpha=0.7)
    ax1.arrow(0, 0, 0, I_y,
              head_width=V_max * 0.03, head_length=V_max * 0.03,
              fc='lightblue', ec='lightblue',
              linestyle='--', alpha=0.7)

    # napięcia na elementach (dla RLC)
    if circuit_type == 'RLC':
        ax1.arrow(0, 0,
                  U_R_mag * np.cos(I_angle),
                  U_R_mag * np.sin(I_angle),
                  head_width=V_max * 0.04, head_length=V_max * 0.04,
                  fc='green', ec='green', alpha=0.8, label='U_R')

        U_L_angle = I_angle + np.pi/2
        ax1.arrow(U_R_mag * np.cos(I_angle),
                  U_R_mag * np.sin(I_angle),
                  U_L_mag * np.cos(U_L_angle),
                  U_L_mag * np.sin(U_L_angle),
                  head_width=V_max * 0.04, head_length=V_max * 0.04,
                  fc='orange', ec='orange', alpha=0.8, label='U_L')

        U_C_angle = I_angle - np.pi/2
        ax1.arrow(U_R_mag * np.cos(I_angle) + U_L_mag * np.cos(U_L_angle),
                  U_R_mag * np.sin(I_angle) + U_L_mag * np.sin(U_L_angle),
                  U_C_mag * np.cos(U_C_angle),
                  U_C_mag * np.sin(U_C_angle),
                  head_width=V_max * 0.04, head_length=V_max * 0.04,
                  fc='purple', ec='purple', alpha=0.8, label='U_C')

    ax1.set_xlim(-V_max * 1.3, V_max * 1.3)
    ax1.set_ylim(-V_max * 1.3, V_max * 1.3)
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    ax1.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    ax1.set_xlabel('Re')
    ax1.set_ylabel('Im')
    ax1.legend(loc='upper right')
    ax1.set_title('Wykres wskazowy')

    # przebiegi czasowe
    if circuit_type == 'Rezystancyjny R':
        i_t = current_resistor(t, V_max, R, phase_total)
    elif circuit_type == 'Cewka L':
        i_t = current_inductor(t, V_max, L, phase_total)
    elif circuit_type == 'Kondensator C':
        i_t = current_capacitor(t, V_max, C, phase_total)
    else:
        i_t = current_RLC(t, V_max, R, L, C, phase_total)

    v_t = voltage(t, V_max, phase_total)

    ax2.plot(t, v_t, 'r-', linewidth=2, label='Napięcie U')
    ax2.plot(t, i_t, 'b-', linewidth=2, label='Prąd I')

    if circuit_type == 'RLC':
        u_R = i_t * R
        dt_local = t[1] - t[0]
        u_L = L * np.gradient(i_t, dt_local)
        u_C = (1 / C) * np.cumsum(i_t) * dt_local

        ax2.plot(t, u_R, 'g--', alpha=0.7, label='U_R')
        ax2.plot(t, u_L, 'orange', linestyle='--', alpha=0.7, label='U_L')
        ax2.plot(t, u_C, 'purple', linestyle='--', alpha=0.7, label='U_C')

    ax2.axhline(0, color='k', linewidth=1, linestyle='-', alpha=0.5)
    ax2.axvline(0, color='k', linewidth=1, linestyle='-', alpha=0.5)

    # pionowa linia pokazująca aktualny czas t_current
    ax2.axvline(t_current, color='k', linestyle='--', alpha=0.7)

    ax2.grid(True, alpha=0.3)
    ax2.legend()
    ax2.set_title('Przebiegi czasowe')
    ax2.set_xlabel('Czas [s]')
    ax2.set_ylabel('Amplituda [V/A]')

    # informacje o fazach
    phase_deg = np.degrees(phase_total)
    I_phase_deg = np.degrees(I_angle)
    phase_diff = I_phase_deg - phase_deg

    info_text = (
        f'Faza napięcia: {phase_deg:.1f}°\n'
        f'Faza prądu: {I_phase_deg:.1f}°\n'
        f'Przesunięcie: {phase_diff:.1f}°'
    )
    ax2.text(0.02, 0.98, info_text,
             transform=ax2.transAxes, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='lightpink', alpha=0.5))

    plt.draw()


def circuit_change(label):
    global circuit_type
    circuit_type = label
    update(None)


radio.on_clicked(circuit_change)


def animate(frame):
    """Funkcja wywoływana przez FuncAnimation dla kolejnych klatek."""
    global time_phase, t_current

    speed = slider_speed.val  # 0.1x–5x

    # przesuwamy aktualny czas z uwzględnieniem prędkości
    t_current = (t_current + speed * dt) % t[-1]
    time_phase = omega * t_current  # faza = omega * t

    update(None)
    return []


def toggle_animation(event):
    global anim_running
    if anim_running:
        anim.event_source.stop()
        anim_running = False
        button_anim.label.set_text('Start')
    else:
        anim.event_source.start()
        anim_running = True
        button_anim.label.set_text('Stop')

def reset(event):
    """Reset wszystkich parametrów do wartości początkowych
    i uruchomienie animacji, jeśli była zatrzymana."""
    global time_phase, t_current, circuit_type, anim_running

    # reset czasu i fazy
    time_phase = 0.0
    t_current = 0.0

    # reset suwaków
    slider_V.reset()
    slider_R.reset()
    slider_L.reset()
    slider_C.reset()
    slider_phase.reset()
    slider_speed.reset()

    # reset typu obwodu
    circuit_type = 'Rezystancyjny R'
    radio.set_active(0)

button_anim.on_clicked(toggle_animation)
button_reset.on_clicked(reset)

# powiązanie suwaków z aktualizacją
slider_V.on_changed(update)
slider_R.on_changed(update)
slider_L.on_changed(update)
slider_C.on_changed(update)
slider_phase.on_changed(update)
# slider_speed nie musi wywoływać update, bo jest odczytywany w animate

# pierwsze rysowanie
update(None)

# animacja
anim = FuncAnimation(fig,
                     animate,
                     frames=1000,
                     interval=20,
                     repeat=True)

plt.show()
