import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
import tkinter as tk
from tkinter import messagebox
import warnings

warnings.filterwarnings("ignore")

custom_centers = []

def show_center_fields(*args):
    """Показва полетата за центрове според броя на клъстерите"""
    for w in center_frame.winfo_children():
        w.destroy()
    global center_entries
    center_entries = []
    try:
        n = int(cluster_entry.get())
        if n < 2 or n > 6:
            messagebox.showwarning("Invalid Input", "Number of clusters must be between 2 and 6!")
            return
    except:
        return

    for i in range(n):
        lbl = tk.Label(center_frame, text=f"Cluster {i+1} center (x,y,z):",
                       fg="#D8DEE9", bg="#2E3440", font=("Segoe UI", 11))
        lbl.pack(pady=3)
        e = tk.Entry(center_frame, font=("Segoe UI", 12), justify='center',
                     bg="#3B4252", fg="#ECEFF4", insertbackground="white",
                     relief="flat", highlightthickness=1, highlightcolor="#81A1C1")
        e.pack(pady=2, ipady=3)
        center_entries.append(e)

def start_kmeans():
    """Стартира K-Means след въвеждане"""
    global k, num_points_per_cluster, custom_centers, rotation_speed, trails_enabled

    try:
        k = int(cluster_entry.get())
        if k < 2 or k > 6:
            messagebox.showwarning("Invalid Input", "Number of clusters must be between 2 and 6! Using k=3.")
            k = 3
    except:
        k = 3

    try:
        num_points_per_cluster = int(points_entry.get())
        if num_points_per_cluster < 1:
            num_points_per_cluster = 50
    except:
        num_points_per_cluster = 50

    rotation_speed = speed_slider.get()
    trails_enabled = trail_var.get()

    custom_centers.clear()
    for e in center_entries:
        val = e.get()
        if val and ',' in val:
            try:
                x, y, z = map(float, val.split(','))
                custom_centers.append((x, y, z))
            except:
                pass
    root.destroy()

root = tk.Tk()
root.title("3D K-Means Galaxy Control Panel")
root.geometry("500x660")
root.configure(bg="#2E3440")

tk.Label(root, text="3D K-Means Clustering Settings",
         font=("Segoe UI Semibold", 16), fg="#88C0D0", bg="#2E3440").pack(pady=15)

tk.Label(root, text="Number of clusters (2–6):", fg="#ECEFF4", bg="#2E3440").pack()
cluster_entry = tk.Entry(root, font=("Segoe UI", 12), justify='center',
                         bg="#3B4252", fg="#ECEFF4", relief="flat", highlightthickness=1)
cluster_entry.insert(0, "3")
cluster_entry.pack(pady=5, ipady=3)
cluster_entry.bind("<FocusOut>", show_center_fields)

tk.Label(root, text="Points per cluster:", fg="#ECEFF4", bg="#2E3440").pack()
points_entry = tk.Entry(root, font=("Segoe UI", 12), justify='center',
                        bg="#3B4252", fg="#ECEFF4", relief="flat", highlightthickness=1)
points_entry.insert(0, "40")
points_entry.pack(pady=5, ipady=3)

center_frame = tk.Frame(root, bg="#2E3440")
center_frame.pack(pady=10, fill='x')
center_entries = []
show_center_fields()

tk.Label(root, text="Rotation Speed:", fg="#ECEFF4", bg="#2E3440").pack(pady=5)
speed_slider = tk.Scale(root, from_=0.2, to=2.0, resolution=0.1, orient="horizontal",
                        bg="#2E3440", fg="#ECEFF4", troughcolor="#4C566A", highlightthickness=0)
speed_slider.set(0.7)
speed_slider.pack(pady=5)

trail_var = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="Show Trails (Cluster Paths)", variable=trail_var,
               fg="#ECEFF4", bg="#2E3440", selectcolor="#4C566A",
               font=("Segoe UI", 10)).pack(pady=3)

def on_hover(e): start_btn.config(bg="#81A1C1")
def off_hover(e): start_btn.config(bg="#88C0D0")

start_btn = tk.Button(root, text="🚀 Launch Visualization", font=("Segoe UI Semibold", 13),
                      bg="#88C0D0", fg="#2E3440", activebackground="#81A1C1",
                      relief="flat", command=start_kmeans, cursor="hand2")
start_btn.pack(pady=20, ipadx=10, ipady=6)
start_btn.bind("<Enter>", on_hover)
start_btn.bind("<Leave>", off_hover)

tk.Label(root, text="Made with numpy", fg="#4C566A",
         bg="#2E3440", font=("Segoe UI", 9)).pack(side="bottom", pady=10)

root.mainloop()

np.random.seed(42)
centers = custom_centers if custom_centers else [
    (np.random.rand() * 8, np.random.rand() * 8, np.random.rand() * 8)
    for _ in range(k)
]
points = [np.random.normal(loc=(cx, cy, cz), scale=0.5, size=(num_points_per_cluster, 3)) for cx, cy, cz in centers]
X = np.vstack(points)

kmeans = KMeans(n_clusters=k, init='random', n_init=1, max_iter=1, random_state=42)

plt.style.use('dark_background')
plt.rcParams['font.family'] = 'Segoe UI'

fig = plt.figure(figsize=(9, 7))
ax = fig.add_subplot(111, projection='3d')
ax.set_facecolor("#0E1117")
fig.patch.set_facecolor("#0E1117")
ax.grid(False)

ax.set_xlabel("X", color="#D8DEE9")
ax.set_ylabel("Y", color="#D8DEE9")
ax.set_zlabel("Z", color="#D8DEE9")

title_text = ax.text2D(0.05, 0.93, "", transform=ax.transAxes, fontsize=14,
                       color="#88C0D0", fontweight='bold')

cmap = plt.cm.get_cmap("plasma")
scatter = ax.scatter(X[:, 0], X[:, 1], X[:, 2], c='gray', s=35, alpha=0.6, depthshade=True)
centers_plot = ax.scatter([], [], [], c='#FFD43B', s=250, marker='X', edgecolors='black', linewidths=1.2)
trail_lines = [ax.plot([], [], [], '-', lw=2.3, alpha=0.8, color=cmap(i / k))[0] for i in range(k)]

center_history = [[] for _ in range(k)]
motion_scale = 0.008
frames_total = 180
paused = False
zoom_phase = False

def on_click(event):
    global paused
    paused = not paused
fig.canvas.mpl_connect('button_press_event', on_click)

def update(frame):
    global kmeans, X, paused, zoom_phase

    if paused:
        return [scatter, centers_plot, *trail_lines]

    X += (np.random.rand(*X.shape) - 0.5) * motion_scale

    if frame % 3 == 0:
        kmeans = KMeans(n_clusters=k,
                        init=kmeans.cluster_centers_ if frame > 0 else 'random',
                        n_init=1, max_iter=1, random_state=42)
        kmeans.fit(X)

    labels = kmeans.labels_
    scatter._offsets3d = (X[:, 0], X[:, 1], X[:, 2])
    scatter.set_array(np.array(labels))
    scatter.set_cmap("plasma")

    for i in range(k):
        color = cmap((i / k + 0.015 * np.sin(frame / 10)) % 1)
        trail_lines[i].set_color(color)

    centers_plot._offsets3d = (
        kmeans.cluster_centers_[:, 0],
        kmeans.cluster_centers_[:, 1],
        kmeans.cluster_centers_[:, 2]
    )

    if trails_enabled:
        for i in range(k):
            center_history[i].append(kmeans.cluster_centers_[i])
            if len(center_history[i]) > 1:
                trail = np.array(center_history[i])
                trail_lines[i].set_data(trail[:, 0], trail[:, 1])
                trail_lines[i].set_3d_properties(trail[:, 2])

    mean_center = X.mean(axis=0)
    max_range = np.ptp(X, axis=0).max() / 2
    scale_factor = 1.0
    elev, azim = 25, frame * rotation_speed
    ax.dist = 10
    fig.patch.set_facecolor("#0E1117")
    ax.set_facecolor("#0E1117")

    if frame > frames_total * 0.7 and frame <= frames_total * 0.85:
        zoom_phase = True
        progress = (frame - frames_total * 0.7) / (frames_total * 0.15)
        scale_factor = 1 - 0.4 * progress
        elev = 25 + np.sin(frame / 15) * 2
        azim *= (1 - 0.4 * progress)
        ax.dist = 10 - 5 * progress
        bg_shade = 0.07 + 0.15 * progress
        fig.patch.set_facecolor((bg_shade, bg_shade, bg_shade))
        ax.set_facecolor((bg_shade, bg_shade, bg_shade))

    elif frame > frames_total * 0.85:
        zoom_phase = False
        progress = (frame - frames_total * 0.85) / (frames_total * 0.15)
        scale_factor = 0.6 + 0.4 * progress
        elev = 25 + np.sin(frame / 20) * 3
        azim *= (0.6 + 0.4 * progress)
        ax.dist = 5 + 5 * progress
        bg_shade = 0.22 - 0.15 * progress
        fig.patch.set_facecolor((bg_shade, bg_shade, bg_shade))
        ax.set_facecolor((bg_shade, bg_shade, bg_shade))

    ax.view_init(elev=elev, azim=azim)

    ax.set_xlim(mean_center[0] - max_range * scale_factor, mean_center[0] + max_range * scale_factor)
    ax.set_ylim(mean_center[1] - max_range * scale_factor, mean_center[1] + max_range * scale_factor)
    ax.set_zlim(mean_center[2] - max_range * scale_factor, mean_center[2] + max_range * scale_factor)

    title_text.set_text(f"3D K-Means Dynamic Galaxy — Iteration {frame + 1} / {frames_total}")

    if frame >= frames_total - 1:
        ani.event_source.stop()
        ax.dist = 10
        title_text.set_text("Final Scene — Galaxy Drift Complete")

    return [scatter, centers_plot, *trail_lines, title_text]

ani = FuncAnimation(fig, update, frames=frames_total, interval=80, blit=False, repeat=False)
plt.tight_layout()
plt.show()