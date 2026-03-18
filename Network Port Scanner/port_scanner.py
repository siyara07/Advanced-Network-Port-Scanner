import socket
import threading
import customtkinter as ctk
from tkinter import messagebox, filedialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

stop_scan = False
results = []

# Common + Fast ports
COMMON_PORTS = {
    21: "FTP", 22: "SSH", 80: "HTTP", 443: "HTTPS",
    3306: "MySQL", 8080: "HTTP-Proxy"
}

FAST_PORTS = [
    21, 22, 23, 25, 53,
    80, 110, 139, 143, 443,
    445, 3389, 8080, 8443
]

# Banner grabbing
def grab_banner(ip, port):
    try:
        sock = socket.socket()
        sock.settimeout(1)
        sock.connect((ip, port))
        banner = sock.recv(1024).decode().strip()
        sock.close()
        return banner
    except:
        return "No Banner"

# Scan single port
def scan_port(ip, port):
    global results
    try:
        sock = socket.socket()
        sock.settimeout(0.5)

        if sock.connect_ex((ip, port)) == 0:
            service = COMMON_PORTS.get(port, "Unknown")
            banner = grab_banner(ip, port)

            result = f"[OPEN] {ip}:{port} ({service}) | {banner}"
            results.append(result)

            result_box.insert("end", result + "\n")
            result_box.see("end")

        sock.close()
    except:
        pass

# Scan ports range
def scan_ports(ip, start_port, end_port):
    global stop_scan

    threads = []
    for port in range(start_port, end_port + 1):
        if stop_scan:
            break

        t = threading.Thread(target=scan_port, args=(ip, port))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    status_label.configure(text="Scan Completed ✅")

# ⚡ Fast scan
def fast_scan(ip):
    global stop_scan

    threads = []
    status_label.configure(text=f"⚡ Fast Scanning {ip}...")

    for port in FAST_PORTS:
        if stop_scan:
            break

        t = threading.Thread(target=scan_port, args=(ip, port))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    status_label.configure(text="Fast Scan Completed ⚡")

# 🌐 Network scan
def scan_network():
    global stop_scan, results
    stop_scan = False
    results = []
    result_box.delete("1.0", "end")

    base_ip = entry_ip.get()

    try:
        start_port = int(entry_start.get())
        end_port = int(entry_end.get())
    except:
        messagebox.showerror("Error", "Invalid ports")
        return

    status_label.configure(text="Scanning Network...")

    for i in range(1, 255):
        if stop_scan:
            break

        ip = f"{base_ip}.{i}"
        result_box.insert("end", f"\n--- {ip} ---\n")

        scan_ports(ip, start_port, end_port)

    status_label.configure(text="Network Scan Completed 🌐")

# Start normal scan
def start_scan():
    global stop_scan, results
    stop_scan = False
    results = []
    result_box.delete("1.0", "end")

    try:
        ip = socket.gethostbyname(entry_ip.get())
        start_port = int(entry_start.get())
        end_port = int(entry_end.get())
    except:
        messagebox.showerror("Error", "Invalid input")
        return

    status_label.configure(text=f"Scanning {ip}...")
    threading.Thread(target=scan_ports, args=(ip, start_port, end_port)).start()

# Start fast scan safely
def start_fast_scan():
    global stop_scan, results
    stop_scan = False
    results = []
    result_box.delete("1.0", "end")

    try:
        ip = socket.gethostbyname(entry_ip.get())
    except:
        messagebox.showerror("Error", "Invalid Host")
        return

    threading.Thread(target=fast_scan, args=(ip,)).start()

# Stop scan
def stop_scan_func():
    global stop_scan
    stop_scan = True
    status_label.configure(text="Stopped ❌")

# Export results
def export_results():
    file = filedialog.asksaveasfilename(defaultextension=".txt")
    if file:
        with open(file, "w") as f:
            for line in results:
                f.write(line + "\n")
        messagebox.showinfo("Saved", "Results exported successfully")

# GUI
app = ctk.CTk()
app.title("💀 Hacker Port Scanner")
app.geometry("900x550")

# Sidebar
sidebar = ctk.CTkFrame(app, width=200)
sidebar.pack(side="left", fill="y")

ctk.CTkLabel(sidebar, text="⚡ Scanner", font=("Arial", 18)).pack(pady=20)

entry_ip = ctk.CTkEntry(sidebar, placeholder_text="IP / Domain or 192.168.1")
entry_ip.pack(pady=10, padx=10)

entry_start = ctk.CTkEntry(sidebar, placeholder_text="Start Port")
entry_start.pack(pady=10, padx=10)

entry_end = ctk.CTkEntry(sidebar, placeholder_text="End Port")
entry_end.pack(pady=10, padx=10)

ctk.CTkButton(sidebar, text="🎯 Single Scan", command=start_scan).pack(pady=5)
ctk.CTkButton(sidebar, text="⚡ Fast Scan", command=start_fast_scan).pack(pady=5)
ctk.CTkButton(sidebar, text="🌐 Network Scan", command=lambda: threading.Thread(target=scan_network).start()).pack(pady=5)

ctk.CTkButton(sidebar, text="💾 Export Results", command=export_results).pack(pady=5)
ctk.CTkButton(sidebar, text="🛑 Stop", fg_color="red", command=stop_scan_func).pack(pady=5)

# Main area
main_frame = ctk.CTkFrame(app)
main_frame.pack(side="right", expand=True, fill="both")

status_label = ctk.CTkLabel(main_frame, text="Idle", text_color="lightgreen")
status_label.pack(pady=10)

result_box = ctk.CTkTextbox(main_frame, text_color="lightgreen")
result_box.pack(expand=True, fill="both", padx=10, pady=10)

app.mainloop()