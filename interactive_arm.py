import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, CheckButtons
import math


# ==========================================
# 1. System Parameters
# ==========================================
DESK_W = 200
DESK_D = 55

# Arm Specifications
ARMS = {
    'Sanwa 100-LA050': {
        'h_base': 18.0,
        'l1': 23.0,
        'l1_pitch': 45.0,
        'l2': 22.0,
        'l3': 4.0,
        'l4': 4.5,
        'clamp_w': 4.5
    },
    'Dell HDA26': {
        'h_base': 10.4,     # 4.10"
        'l1': 30.6,         # Derived from 28.1cm horiz, 12.1cm vert
        'l1_pitch': 23.3,
        'l2': 34.7,         # 13.64"
        'l3': 3.6,
        'l4': 4.5,
        'clamp_w': 5.6
    }
}

# Monitor Specs
MONITORS = {
    'U4025QW (40")': {'w': 94.7, 'h': 41.9},
    'U5226KW (52")': {'w': 122.3, 'h': 52.9}
}

# ==========================================
# 2. 3D Kinematics Calculation
# ==========================================
def calc_kinematics_3d(base_x, t1, t2, pitch2, t_mon, mon_w, mon_h, arm_specs, custom_h_base=None):
    """
    Calculate 3D positions of the arm nodes.
    Angles: 0=Right, 90=Forward(away from wall), 180=Left.
    Pitch: 0=Horizontal, + = Up, - = Down.
    Returns: P0, P1, P2, P3, P4, edge_L, edge_R (Top Down), edge_B, edge_T (Front View)
    """
    rad1, rad2, rad_mon = map(math.radians, [t1, t2, t_mon])
    p2_rad = math.radians(pitch2)
    p1_rad = math.radians(arm_specs['l1_pitch'])
    
    # Node 0: Base
    h_base = custom_h_base if custom_h_base is not None else arm_specs['h_base']
    p0 = np.array([base_x, 0.0, h_base])
    
    # Node 1: Elbow (End of L1) - L1 has a fixed upward pitch
    l1 = arm_specs['l1']
    l1_proj = l1 * math.cos(p1_rad)
    l1_z = l1 * math.sin(p1_rad)
    p1 = p0 + np.array([l1_proj * math.cos(rad1), l1_proj * math.sin(rad1), l1_z])
    
    # Node 2: Wrist (End of L2) - L2 pitches and pans
    l2 = arm_specs['l2']
    l2_proj = l2 * math.cos(p2_rad)
    l2_z = l2 * math.sin(p2_rad)
    p2 = p1 + np.array([l2_proj * math.cos(rad2), l2_proj * math.sin(rad2), l2_z])
    
    # Node 3: VESA head center (L3) - Parallel linkage keeps it horizontal. Pan same as L2.
    l3 = arm_specs['l3']
    p3 = p2 + np.array([l3 * math.cos(rad2), l3 * math.sin(rad2), 0.0])
    
    # Node 4: Panel center (L4)
    l4 = arm_specs['l4']
    p4 = p3 + np.array([l4 * math.cos(rad_mon), l4 * math.sin(rad_mon), 0.0])
    
    # Screen edges for Top-Down view
    half_w = mon_w / 2.0
    edge_vec = np.array([-math.sin(rad_mon), math.cos(rad_mon), 0.0]) * half_w
    edge_L = p4 - edge_vec
    edge_R = p4 + edge_vec
    
    return p0, p1, p2, p3, p4, edge_L, edge_R, mon_w, mon_h, rad_mon

# ==========================================
# 3. GUI Initialization
# ==========================================
fig = plt.figure(figsize=(14, 10))
fig.canvas.manager.set_window_title('VESA Mounting Simulation')

# Subplots
ax_top = plt.axes([0.1, 0.70, 0.8, 0.25])
ax_front = plt.axes([0.1, 0.37, 0.8, 0.28])

# Top-Down Setup
ax_top.set_title('Top-Down View (X-Y)', fontsize=14)
ax_top.set_xlim(-120, 120)
ax_top.set_ylim(-10, 80)
ax_top.set_aspect('equal')
ax_top.set_ylabel('Y (cm)')
ax_top.grid(True, linestyle=':')
desk_patch = plt.Rectangle((-DESK_W/2, 0), DESK_W, DESK_D, fill=True, color='#eef2f3', label='Desk Area')
ax_top.add_patch(desk_patch)
ax_top.plot([0, 0], [0, DESK_D], 'k--', alpha=0.3)

# Front View Setup
ax_front.set_title('Front View (X-Z)', fontsize=14)
ax_front.set_xlim(-120, 120)
ax_front.set_ylim(0, 110)
ax_front.set_aspect('equal')
ax_front.set_xlabel('X (cm)')
ax_front.set_ylabel('Z (cm) - Height')
ax_front.grid(True, linestyle=':')

# Initialize Lines (Left)
c_L = 'blue'
c_arm = '#888'
lines_top_L = {
    'bracket': ax_top.plot([], [], '-', color='#444', lw=8, solid_capstyle='butt')[0],
    'arm1': ax_top.plot([], [], 'o-', color=c_arm, lw=4)[0],
    'arm2': ax_top.plot([], [], 'o-', color='#aaa', lw=4)[0],
    'ext':  ax_top.plot([], [], 'o-', color='#ccc', lw=3)[0],
    'vesa': ax_top.plot([], [], '-', color='red', lw=2)[0],
    'mon':  ax_top.plot([], [], '-', color=c_L, lw=6, label='Left Mon')[0],
}
lines_front_L = {
    'bracket': ax_front.plot([], [], '-', color='#444', lw=8, solid_capstyle='butt')[0],
    'arm1': ax_front.plot([], [], 'o-', color=c_arm, lw=4)[0],
    'arm2': ax_front.plot([], [], 'o-', color='#aaa', lw=4)[0],
    'ext':  ax_front.plot([], [], 'o-', color='#ccc', lw=3)[0],
    'vesa': ax_front.plot([], [], '-', color='red', lw=2)[0],
    'mon':  ax_front.plot([], [], '-', color=c_L, lw=4, alpha=0.5)[0],
}

# Initialize Lines (Right)
c_R = 'green'
lines_top_R = {
    'bracket': ax_top.plot([], [], '-', color='#444', lw=8, solid_capstyle='butt')[0],
    'arm1': ax_top.plot([], [], 'o-', color=c_arm, lw=4)[0],
    'arm2': ax_top.plot([], [], 'o-', color='#aaa', lw=4)[0],
    'ext':  ax_top.plot([], [], 'o-', color='#ccc', lw=3)[0],
    'vesa': ax_top.plot([], [], '-', color='red', lw=2)[0],
    'mon':  ax_top.plot([], [], '-', color=c_R, lw=6, label='Right Mon')[0],
}
lines_front_R = {
    'bracket': ax_front.plot([], [], '-', color='#444', lw=8, solid_capstyle='butt')[0],
    'arm1': ax_front.plot([], [], 'o-', color=c_arm, lw=4)[0],
    'arm2': ax_front.plot([], [], 'o-', color='#aaa', lw=4)[0],
    'ext':  ax_front.plot([], [], 'o-', color='#ccc', lw=3)[0],
    'vesa': ax_front.plot([], [], '-', color='red', lw=2)[0],
    'mon':  ax_front.plot([], [], '-', color=c_R, lw=4, alpha=0.5)[0],
}

text_base_L = ax_top.text(0, -2, '', ha='center', va='top', fontsize=9, color=c_L, bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=1))
text_base_R = ax_top.text(0, -2, '', ha='center', va='top', fontsize=9, color=c_R, bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=1))

# ==========================================
# 4. Sliders and Radios
# ==========================================
axcolor = 'lightgoldenrodyellow'

# Global Sliders
ax_desk_w = plt.axes([0.4, 0.21, 0.2, 0.02], facecolor=axcolor)
ax_h_base = plt.axes([0.4, 0.25, 0.2, 0.02], facecolor=axcolor)
ax_hole_w = plt.axes([0.4, 0.29, 0.2, 0.02], facecolor=axcolor)
slider_desk_w = Slider(ax_desk_w, 'Desk Width', 100, 300, valinit=DESK_W, valstep=1)
slider_h_base = Slider(ax_h_base, 'Base Height', 0, 40, valinit=ARMS['Sanwa 100-LA050']['h_base'], valstep=1)
slider_hole_w = Slider(ax_hole_w, 'Hole Width', 5.0, 30.0, valinit=13.0, valstep=0.5)

# Left Side Controls
ax_radio_L = plt.axes([0.02, 0.27, 0.12, 0.06], facecolor=axcolor)
ax_radio_L.set_title('Left Monitor', fontsize=9)
radio_L = RadioButtons(ax_radio_L, list(MONITORS.keys()), active=0)

ax_check_L = plt.axes([0.02, 0.22, 0.12, 0.03], facecolor=axcolor)
check_L = CheckButtons(ax_check_L, ['Portrait'], [False])

ax_radio_arm_L = plt.axes([0.02, 0.12, 0.12, 0.06], facecolor=axcolor)
ax_radio_arm_L.set_title('Left Arm', fontsize=9)
radio_arm_L = RadioButtons(ax_radio_arm_L, list(ARMS.keys()), active=0)

# Right Side Controls
ax_radio_R = plt.axes([0.86, 0.27, 0.12, 0.06], facecolor=axcolor)
ax_radio_R.set_title('Right Monitor', fontsize=9)
radio_R = RadioButtons(ax_radio_R, list(MONITORS.keys()), active=0)

ax_check_R = plt.axes([0.86, 0.22, 0.12, 0.03], facecolor=axcolor)
check_R = CheckButtons(ax_check_R, ['Portrait'], [False])

ax_radio_arm_R = plt.axes([0.86, 0.12, 0.12, 0.06], facecolor=axcolor)
ax_radio_arm_R.set_title('Right Arm', fontsize=9)
radio_arm_R = RadioButtons(ax_radio_arm_R, list(ARMS.keys()), active=0)

# Left and Right Sliders
slider_axes = {
    'Base_L': plt.axes([0.24, 0.17, 0.22, 0.02], facecolor=axcolor),
    'Offset_L': plt.axes([0.24, 0.14, 0.22, 0.02], facecolor=axcolor),
    'T1_L': plt.axes([0.24, 0.11, 0.22, 0.02], facecolor=axcolor),
    'T2_L': plt.axes([0.24, 0.08, 0.22, 0.02], facecolor=axcolor),
    'Pitch_L': plt.axes([0.24, 0.05, 0.22, 0.02], facecolor=axcolor),
    'T_Mon_L': plt.axes([0.24, 0.02, 0.22, 0.02], facecolor=axcolor),
    
    'Base_R': plt.axes([0.56, 0.17, 0.22, 0.02], facecolor=axcolor),
    'Offset_R': plt.axes([0.56, 0.14, 0.22, 0.02], facecolor=axcolor),
    'T1_R': plt.axes([0.56, 0.11, 0.22, 0.02], facecolor=axcolor),
    'T2_R': plt.axes([0.56, 0.08, 0.22, 0.02], facecolor=axcolor),
    'Pitch_R': plt.axes([0.56, 0.05, 0.22, 0.02], facecolor=axcolor),
    'T_Mon_R': plt.axes([0.56, 0.02, 0.22, 0.02], facecolor=axcolor),
}

sliders = {
    'base_L': Slider(slider_axes['Base_L'], 'L Hole X', -90, -10, valinit=-60, valstep=1),
    'offset_L': Slider(slider_axes['Offset_L'], 'L Offset', -4.2, 4.2, valinit=0, valstep=0.1),
    't1_L': Slider(slider_axes['T1_L'], 'L Arm 1 Pan', 0, 180, valinit=169, valstep=1),
    't2_L': Slider(slider_axes['T2_L'], 'L Arm 2 Pan', 0, 180, valinit=11, valstep=1),
    'pitch_L': Slider(slider_axes['Pitch_L'], 'L Arm 2 Pitch', -45, 45, valinit=9, valstep=1),
    't_mon_L': Slider(slider_axes['T_Mon_L'], 'L Monitor Pan', 0, 180, valinit=80, valstep=1),
    
    'base_R': Slider(slider_axes['Base_R'], 'R Hole X', 10, 90, valinit=60, valstep=1),
    'offset_R': Slider(slider_axes['Offset_R'], 'R Offset', -4.2, 4.2, valinit=0, valstep=0.1),
    't1_R': Slider(slider_axes['T1_R'], 'R Arm 1 Pan', 0, 180, valinit=11, valstep=1),
    't2_R': Slider(slider_axes['T2_R'], 'R Arm 2 Pan', 0, 180, valinit=169, valstep=1),
    'pitch_R': Slider(slider_axes['Pitch_R'], 'R Arm 2 Pitch', -45, 45, valinit=9, valstep=1),
    't_mon_R': Slider(slider_axes['T_Mon_R'], 'R Monitor Pan', 0, 180, valinit=100, valstep=1),
}

def arm_changed_L(label=None):
    if label is None:
        label = radio_arm_L.value_selected
    arm = ARMS[label]
    hole_w = slider_hole_w.val
    max_off = math.floor(max(0.0, (hole_w - arm.get('clamp_w', 5.0)) / 2.0) * 10.0) / 10.0
    slider = sliders['offset_L']
    slider.valmin = -max_off
    slider.valmax = max_off
    slider.ax.set_xlim(-max_off, max_off)
    if slider.val < -max_off:
        slider.set_val(-max_off)
    elif slider.val > max_off:
        slider.set_val(max_off)
    fig.canvas.draw_idle()
    update()

def arm_changed_R(label=None):
    if label is None:
        label = radio_arm_R.value_selected
    arm = ARMS[label]
    hole_w = slider_hole_w.val
    max_off = math.floor(max(0.0, (hole_w - arm.get('clamp_w', 5.0)) / 2.0) * 10.0) / 10.0
    slider = sliders['offset_R']
    slider.valmin = -max_off
    slider.valmax = max_off
    slider.ax.set_xlim(-max_off, max_off)
    if slider.val < -max_off:
        slider.set_val(-max_off)
    elif slider.val > max_off:
        slider.set_val(max_off)
    fig.canvas.draw_idle()
    update()

radio_arm_L.on_clicked(arm_changed_L)
radio_arm_R.on_clicked(arm_changed_R)

# ==========================================
# 5. Update Logic
# ==========================================
def draw_front_monitor(p4, mon_w, mon_h, rad_mon, line_mon):
    # Calculate screen projection in X-Z plane
    half_w = mon_w / 2.0
    dx = -math.sin(rad_mon) * half_w
    
    # 4 corners of the monitor in Front View
    x_left = p4[0] - dx
    x_right = p4[0] + dx
    z_bottom = p4[2] - mon_h / 2.0
    z_top = p4[2] + mon_h / 2.0
    
    # Draw a rectangle-ish shape
    xs = [x_left, x_left, x_right, x_right, x_left]
    zs = [z_bottom, z_top, z_top, z_bottom, z_bottom]
    line_mon.set_data(xs, zs)

def update(val=None):
    desk_w = slider_desk_w.val
    desk_patch.set_bounds(-desk_w/2, 0, desk_w, DESK_D)
    
    h_base_val = slider_h_base.val
    
    mon_L_specs = MONITORS[radio_L.value_selected]
    mon_R_specs = MONITORS[radio_R.value_selected]
    
    mw_L, mh_L = mon_L_specs['w'], mon_L_specs['h']
    if check_L.get_status()[0]:
        mw_L, mh_L = mh_L, mw_L
        
    mw_R, mh_R = mon_R_specs['w'], mon_R_specs['h']
    if check_R.get_status()[0]:
        mw_R, mh_R = mh_R, mw_R
    
    hw2 = slider_hole_w.val / 2.0
    
    # Left
    hole_x_L = sliders['base_L'].val
    bx_L = hole_x_L + sliders['offset_L'].val
    t1_L, t2_L = sliders['t1_L'].val, sliders['t2_L'].val
    pi_L, tm_L = sliders['pitch_L'].val, sliders['t_mon_L'].val
    
    arm_specs_L = ARMS[radio_arm_L.value_selected]
    p0, p1, p2, p3, p4, eL, eR, mw, mh, rm = calc_kinematics_3d(bx_L, t1_L, t2_L, pi_L, tm_L, mw_L, mh_L, arm_specs_L, h_base_val)
    
    # Update Top-Down Left
    lines_top_L['bracket'].set_data([hole_x_L - hw2, hole_x_L + hw2], [0, 0])
    lines_top_L['arm1'].set_data([p0[0], p1[0]], [p0[1], p1[1]])
    lines_top_L['arm2'].set_data([p1[0], p2[0]], [p1[1], p2[1]])
    lines_top_L['ext'].set_data([p2[0], p3[0]], [p2[1], p3[1]])
    lines_top_L['vesa'].set_data([p3[0], p4[0]], [p3[1], p4[1]])
    lines_top_L['mon'].set_data([eL[0], eR[0]], [eL[1], eR[1]])
    
    # Update Front Left
    lines_front_L['bracket'].set_data([hole_x_L - hw2, hole_x_L + hw2], [0, 0])
    lines_front_L['arm1'].set_data([p0[0], p1[0]], [p0[2], p1[2]])
    lines_front_L['arm2'].set_data([p1[0], p2[0]], [p1[2], p2[2]])
    lines_front_L['ext'].set_data([p2[0], p3[0]], [p2[2], p3[2]])
    lines_front_L['vesa'].set_data([p3[0], p4[0]], [p3[2], p4[2]])
    draw_front_monitor(p4, mw, mh, rm, lines_front_L['mon'])
    
    text_base_L.set_text(f'X: {bx_L:.1f}\n(↔ {abs(bx_L):.1f} cm)')
    text_base_L.set_position((bx_L, -2))
    
    # Right
    hole_x_R = sliders['base_R'].val
    bx_R = hole_x_R + sliders['offset_R'].val
    t1_R, t2_R = sliders['t1_R'].val, sliders['t2_R'].val
    pi_R, tm_R = sliders['pitch_R'].val, sliders['t_mon_R'].val
    
    arm_specs_R = ARMS[radio_arm_R.value_selected]
    p0_r, p1_r, p2_r, p3_r, p4_r, eL_r, eR_r, mw_r, mh_r, rm_r = calc_kinematics_3d(bx_R, t1_R, t2_R, pi_R, tm_R, mw_R, mh_R, arm_specs_R, h_base_val)
    
    # Update Top-Down Right
    lines_top_R['bracket'].set_data([hole_x_R - hw2, hole_x_R + hw2], [0, 0])
    lines_top_R['arm1'].set_data([p0_r[0], p1_r[0]], [p0_r[1], p1_r[1]])
    lines_top_R['arm2'].set_data([p1_r[0], p2_r[0]], [p1_r[1], p2_r[1]])
    lines_top_R['ext'].set_data([p2_r[0], p3_r[0]], [p2_r[1], p3_r[1]])
    lines_top_R['vesa'].set_data([p3_r[0], p4_r[0]], [p3_r[1], p4_r[1]])
    lines_top_R['mon'].set_data([eL_r[0], eR_r[0]], [eL_r[1], eR_r[1]])
    
    # Update Front Right
    lines_front_R['bracket'].set_data([hole_x_R - hw2, hole_x_R + hw2], [0, 0])
    lines_front_R['arm1'].set_data([p0_r[0], p1_r[0]], [p0_r[2], p1_r[2]])
    lines_front_R['arm2'].set_data([p1_r[0], p2_r[0]], [p1_r[2], p2_r[2]])
    lines_front_R['ext'].set_data([p2_r[0], p3_r[0]], [p2_r[2], p3_r[2]])
    lines_front_R['vesa'].set_data([p3_r[0], p4_r[0]], [p3_r[2], p4_r[2]])
    draw_front_monitor(p4_r, mw_r, mh_r, rm_r, lines_front_R['mon'])
    
    text_base_R.set_text(f'X: {bx_R:.1f}\n(↔ {abs(bx_R):.1f} cm)')
    text_base_R.set_position((bx_R, -2))
    
    # Gap calculation (Top-Down shortest distance between inner edges)
    dist1 = math.hypot(eL[0] - eL_r[0], eL[1] - eL_r[1])
    dist2 = math.hypot(eL[0] - eR_r[0], eL[1] - eR_r[1])
    dist3 = math.hypot(eR[0] - eL_r[0], eR[1] - eL_r[1])
    dist4 = math.hypot(eR[0] - eR_r[0], eR[1] - eR_r[1])
    dist = min(dist1, dist2, dist3, dist4)
    ax_top.set_title(f'Top-Down View | Gap: {dist:.1f} cm', fontsize=14)
    fig.canvas.draw_idle()

# Bind events
for key, slider in sliders.items():
    slider.on_changed(update)
slider_desk_w.on_changed(update)
slider_h_base.on_changed(update)

def hole_w_changed(val):
    arm_changed_L()
    arm_changed_R()
slider_hole_w.on_changed(hole_w_changed)

radio_L.on_clicked(update)
radio_R.on_clicked(update)
check_L.on_clicked(update)
check_R.on_clicked(update)

# Initial draw
update(None)
ax_top.legend(loc='upper right')
plt.show()