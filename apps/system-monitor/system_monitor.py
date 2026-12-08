from pathlib import Path
import platform
import time
import psutil
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QPlainTextEdit


def build(w):
    values = w.label("")
    processes = QPlainTextEdit()
    processes.setReadOnly(True)
    w.box.addWidget(processes)
    previous = [time.monotonic(), psutil.net_io_counters()]
    gpu = []
    for card in Path("/sys/class/drm").glob("card[0-9]*"):
        driver = card / "device/driver"
        if driver.is_symlink():
            gpu.append(driver.resolve().name)

    def sample():
        memory, disk = psutil.virtual_memory(), psutil.disk_usage("/")
        now, net = time.monotonic(), psutil.net_io_counters()
        elapsed = max(0.001, now - previous[0])
        rx = (net.bytes_recv - previous[1].bytes_recv) / elapsed / 1024
        tx = (net.bytes_sent - previous[1].bytes_sent) / elapsed / 1024
        previous[:] = now, net
        battery = psutil.sensors_battery()
        temps = getattr(psutil, "sensors_temperatures", lambda: {})()
        cpu_temps = [
            v.current for k, vs in temps.items() if k in ("coretemp", "k10temp", "cpu_thermal") for v in vs
        ]
        values.setText(
            f"{platform.machine()}  ·  Kernel {platform.release()}\nCPU {psutil.cpu_percent():.0f}%   ·   "
            f"RAM {(memory.total - memory.available) / 2**30:.2f} / {memory.total / 2**30:.2f} GiB\n"
            f"Root disk {disk.percent}% used   ·   Network ↓ {rx:.0f} / ↑ {tx:.0f} KiB/s\n"
            f"Graphics {', '.join(gpu) or 'unreported'}   ·   Battery {str(round(battery.percent)) + '%' if battery else 'unreported'}"
            f"   ·   CPU temperature {str(round(max(cpu_temps))) + ' °C' if cpu_temps else 'unreported'}"
        )
        procs = [
            (p.info["memory_info"].rss, p.pid, p.info["name"] or "?")
            for p in psutil.process_iter(["name", "memory_info"])
            if p.info["memory_info"]
        ]
        processes.setPlainText(
            "\n".join(
                f"{rss / 2**20:7.1f} MiB   {pid:6}   {name}"
                for rss, pid, name in sorted(procs, reverse=True)[:35]
            )
        )

    sample()
    timer = QTimer(w)
    timer.timeout.connect(sample)
    timer.start(2500)
