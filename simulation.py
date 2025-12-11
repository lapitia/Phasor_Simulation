import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons

#stałe
f = 50  #częstotliwość [Hz]
omega = 2 * np.pi * f  #częstotliwość kątowa

#funkcje obliczające wartości chwilowe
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

#wykres
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
plt.subplots_adjust(bottom=0.3)

#dane początkowe
V_max0 = 10
R0 = 2
L0 = 0.01
C0 = 0.001
phase0 = 0
t = np.linspace(0, 0.04, 1000)

#typ obwodu
circuit_type = 'Rezystancyjny R'

#aktualizacja
def update(val):
    global circuit_type
    V_max = slider_V.val
    R = slider_R.val
    L = slider_L.val
    C = slider_C.val
    phase = np.radians(slider_phase.val)
    
    ax1.clear()
    ax2.clear()
    
    #obliczenia
    if circuit_type == 'Rezystancyjny R':
        I_angle = phase
        I_mag = V_max / R
        U_R_mag = V_max
        U_L_mag = 0
        U_C_mag = 0
    elif circuit_type == 'Cewka L':
        I_angle = phase - np.pi/2
        I_mag = V_max / (omega * L)
        U_R_mag = 0
        U_L_mag = V_max
        U_C_mag = 0
    elif circuit_type == 'Kondensator C':
        I_angle = phase + np.pi/2
        I_mag = V_max * omega * C
        U_R_mag = 0
        U_L_mag = 0
        U_C_mag = V_max
    else:  # RLC
        Z = np.sqrt(R**2 + (omega*L - 1/(omega*C))**2)
        I_mag = V_max / Z
        I_angle = phase - np.arctan2(omega*L - 1/(omega*C), R)
        U_R_mag = I_mag * R
        U_L_mag = I_mag * omega * L
        U_C_mag = I_mag / (omega * C)
    
    circle = plt.Circle((0, 0), V_max, color='gray', fill=False, linestyle='--', alpha=0.3)
    ax1.add_artist(circle)
    
    #wskaz napięcia (U)
    U_x = V_max * np.cos(phase)
    U_y = V_max * np.sin(phase)
    ax1.arrow(0, 0, U_x, U_y, head_width=V_max*0.05, head_length=V_max*0.05, 
              fc='red', ec='red', linewidth=2, label='U')
    
    #wskaz prądu (I)
    I_x = I_mag * np.cos(I_angle)
    I_y = I_mag * np.sin(I_angle)
    ax1.arrow(0, 0, I_x, I_y, head_width=V_max*0.05, head_length=V_max*0.05, 
              fc='blue', ec='blue', linewidth=2, label='I')
    
    #składowe rzeczywista i urojona
    ax1.arrow(0, 0, I_x, 0, head_width=V_max*0.03, head_length=V_max*0.03, 
              fc='lightblue', ec='lightblue', linestyle='--', alpha=0.7)
    ax1.arrow(0, 0, 0, I_y, head_width=V_max*0.03, head_length=V_max*0.03, 
              fc='lightblue', ec='lightblue', linestyle='--', alpha=0.7)
    
    #napięcia na elementach (dla RLC)
    if circuit_type == 'RLC':
        ax1.arrow(0, 0, U_R_mag * np.cos(I_angle), U_R_mag * np.sin(I_angle), 
                  head_width=V_max*0.04, head_length=V_max*0.04, 
                  fc='green', ec='green', linestyle='-', alpha=0.8, label='U_R')
        
        U_L_angle = I_angle + np.pi/2
        ax1.arrow(U_R_mag * np.cos(I_angle), U_R_mag * np.sin(I_angle), 
                  U_L_mag * np.cos(U_L_angle), U_L_mag * np.sin(U_L_angle), 
                  head_width=V_max*0.04, head_length=V_max*0.04, 
                  fc='orange', ec='orange', linestyle='-', alpha=0.8, label='U_L')
        
        U_C_angle = I_angle - np.pi/2
        ax1.arrow(U_R_mag * np.cos(I_angle) + U_L_mag * np.cos(U_L_angle), 
                  U_R_mag * np.sin(I_angle) + U_L_mag * np.sin(U_L_angle), 
                  U_C_mag * np.cos(U_C_angle), U_C_mag * np.sin(U_C_angle), 
                  head_width=V_max*0.04, head_length=V_max*0.04, 
                  fc='purple', ec='purple', linestyle='-', alpha=0.8, label='U_C')
    
    ax1.set_xlim(-V_max*1.3, V_max*1.3)
    ax1.set_ylim(-V_max*1.3, V_max*1.3)
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='k', linestyle='-', alpha=0.3)
    ax1.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    ax1.set_xlabel('Re')
    ax1.set_ylabel('Im')
    ax1.legend(loc='upper right')
    ax1.set_title('Wykres wskazowy')
    
    if circuit_type == 'Rezystancyjny R':
        i_t = current_resistor(t, V_max, R, phase)
    elif circuit_type == 'Cewka L':
        i_t = current_inductor(t, V_max, L, phase)
    elif circuit_type == 'Kondensator C':
        i_t = current_capacitor(t, V_max, C, phase)
    else:
        i_t = current_RLC(t, V_max, R, L, C, phase)
    
    v_t = voltage(t, V_max, phase)
    ax2.plot(t, v_t, 'r-', linewidth=2, label='Napięcie U')
    ax2.plot(t, i_t, 'b-', linewidth=2, label='Prąd I')
    
    #składowe napięć dla RLC
    if circuit_type == 'RLC':
        u_R = i_t * R
        dt = t[1] - t[0]
        u_L = L * np.gradient(i_t, dt)
        u_C = (1/C) * np.cumsum(i_t) * dt
        
        ax2.plot(t, u_R, 'g--', alpha=0.7, label='U_R')
        ax2.plot(t, u_L, 'orange', linestyle='--', alpha=0.7, label='U_L')
        ax2.plot(t, u_C, 'purple', linestyle='--', alpha=0.7, label='U_C')
    
    ax2.axhline(0, color='k', linewidth=1, linestyle='-', alpha=0.5)
    ax2.axvline(0, color='k', linewidth=1, linestyle='-', alpha=0.5)
    
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    ax2.set_title('Przebiegi czasowe')
    ax2.set_xlabel('Czas [s]')
    ax2.set_ylabel('Amplituda [V/A]')
    
    phase_deg = slider_phase.val
    I_phase_deg = np.degrees(I_angle)
    phase_diff = I_phase_deg - phase_deg
    
    info_text = f'Faza napięcia: {phase_deg:.1f}°\nFaza prądu: {I_phase_deg:.1f}°\nPrzesunięcie: {phase_diff:.1f}°'
    ax2.text(0.02, 0.98, info_text, 
             transform=ax2.transAxes, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='lightpink', alpha=0.5))
    
    plt.draw()

ax_V = plt.axes([0.28, 0.2, 0.65, 0.03])
ax_R = plt.axes([0.28, 0.15, 0.65, 0.03])
ax_L = plt.axes([0.28, 0.1, 0.65, 0.03])
ax_C = plt.axes([0.28, 0.05, 0.65, 0.03])
ax_phase = plt.axes([0.28, 0.0, 0.65, 0.03])

slider_V = Slider(ax_V, 'Napięcie U [V]', 1, 20, valinit=V_max0)
slider_R = Slider(ax_R, 'Rezystancja R [Ω]', 0.1, 10, valinit=R0)
slider_L = Slider(ax_L, 'Indukcyjność L [H]', 0.001, 0.1, valinit=L0)
slider_C = Slider(ax_C, 'Pojemność C [F]', 0.0001, 0.01, valinit=C0)
slider_phase = Slider(ax_phase, 'Faza napięcia [°]', -180, 180, valinit=phase0)

slider_V.on_changed(update)
slider_R.on_changed(update)
slider_L.on_changed(update)
slider_C.on_changed(update)
slider_phase.on_changed(update)

ax_radio = plt.axes([0.02, 0.1, 0.15, 0.15])
radio = RadioButtons(ax_radio, 
                    ['Rezystancyjny R', 'Cewka L', 'Kondensator C', 'RLC'],
                    active=0)

def circuit_change(label):
    global circuit_type
    circuit_type = label
    update(None)

radio.on_clicked(circuit_change)

update(None)
plt.show()
