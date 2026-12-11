
import time
import shutil
import logging
from datetime import datetime

# ==================================
# LOGGING CONFIGURATION
# ==================================

logging.basicConfig(
    filename="logs/monitoring.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# ==================================
# CPU MONITORING
# ==================================

def get_cpu_usage():
    with open("/proc/stat", "r") as file:
        cpu_values = file.readline().split()[1:]

    cpu_values = [int(value) for value in cpu_values]

    idle_time = cpu_values[3] + cpu_values[4]
    total_time = sum(cpu_values)

    return idle_time, total_time


def monitor_cpu():
    idle1, total1 = get_cpu_usage()
    time.sleep(1)

    idle2, total2 = get_cpu_usage()

    total_difference = total2 - total1
    idle_difference = idle2 - idle1

    if total_difference == 0:
        return 0.0

    return 100 * (1 - idle_difference / total_difference)


# ==================================
# RAM MONITORING
# ==================================

def monitor_memory():
    memory_info = {}

    with open("/proc/meminfo", "r") as file:
        for line in file:
            key, value = line.split(":")
            memory_info[key] = int(value.strip().split()[0])

    total_memory = memory_info["MemTotal"]
    available_memory = memory_info["MemAvailable"]

    used_memory = total_memory - available_memory

    return (used_memory / total_memory) * 100


# ==================================
# DISK MONITORING
# ==================================

def monitor_disk(path="/"):
    disk = shutil.disk_usage(path)

    total = disk.total
    used = disk.used
    free = disk.free

    disk_usage = (used / total) * 100

    return disk_usage, total, used, free


# ==================================
# CPU ALERT
# ==================================

def check_cpu_alert(cpu):
    if cpu > 80:
        print("WARNING: High CPU usage detected!")
        logging.warning(f"High CPU usage: {cpu:.2f}%")
    else:
        print("CPU usage is normal.")
        logging.info(f"CPU usage is normal: {cpu:.2f}%")


# ==================================
# RAM ALERT
# ==================================

def check_memory_alert(memory):
    if memory > 80:
        print("WARNING: High RAM usage detected!")
        logging.warning(f"High RAM usage: {memory:.2f}%")
    else:
        print("RAM usage is normal.")
        logging.info(f"RAM usage is normal: {memory:.2f}%")


# ==================================
# DISK ALERT
# ==================================

def check_disk_alert(disk_usage, disk_name):
    if disk_usage > 85:
        print(f"CRITICAL: {disk_name} storage is almost full!")
        logging.critical(
            f"{disk_name} disk usage is critical: {disk_usage:.2f}%"
        )
    else:
        print(f"{disk_name} disk usage is normal.")
        logging.info(
            f"{disk_name} disk usage is normal: {disk_usage:.2f}%"
        )


# ==================================
# REPORT GENERATION
# ==================================

def generate_report(cpu, memory, ubuntu_disk, windows_disk):

    current_time = datetime.now()
    timestamp = current_time.strftime("%Y-%m-%d %H:%M:%S")
    report_date = current_time.strftime("%Y-%m-%d")

    report_filename = f"reports/monitoring_{report_date}.txt"

    report = f"""
========================================
       SYSTEM MONITORING REPORT
Generated At: {timestamp}
========================================

CPU Usage: {cpu:.2f}%
RAM Usage: {memory:.2f}%

--------------- UBUNTU DISK ---------------

Disk Usage: {ubuntu_disk[0]:.2f}%
Total: {ubuntu_disk[1] / (1024**3):.2f} GB
Used: {ubuntu_disk[2] / (1024**3):.2f} GB
Free: {ubuntu_disk[3] / (1024**3):.2f} GB

------------- WINDOWS C DRIVE -------------

Disk Usage: {windows_disk[0]:.2f}%
Total: {windows_disk[1] / (1024**3):.2f} GB
Used: {windows_disk[2] / (1024**3):.2f} GB
Free: {windows_disk[3] / (1024**3):.2f} GB

========================================
"""

    with open(report_filename, "a") as file:
        file.write(report)

    print(f"\nMonitoring report saved successfully: {report_filename}")

    logging.info(f"Monitoring report generated: {report_filename}")


# ==================================
# MAIN PROGRAM
# ==================================

if __name__ == "__main__":

    cpu = monitor_cpu()
    memory = monitor_memory()

    ubuntu_disk = monitor_disk("/")
    windows_disk = monitor_disk("/mnt/c")

    print("\n===== SYSTEM MONITORING REPORT =====")

    print(f"CPU Usage: {cpu:.2f}%")
    print(f"RAM Usage: {memory:.2f}%")

    print("\n--- Ubuntu Disk ---")

    print(f"Disk Usage: {ubuntu_disk[0]:.2f}%")
    print(f"Total: {ubuntu_disk[1] / (1024**3):.2f} GB")
    print(f"Used: {ubuntu_disk[2] / (1024**3):.2f} GB")
    print(f"Free: {ubuntu_disk[3] / (1024**3):.2f} GB")

    print("\n--- Windows C Drive ---")

    print(f"Disk Usage: {windows_disk[0]:.2f}%")
    print(f"Total: {windows_disk[1] / (1024**3):.2f} GB")
    print(f"Used: {windows_disk[2] / (1024**3):.2f} GB")
    print(f"Free: {windows_disk[3] / (1024**3):.2f} GB")

    print("\n===== SYSTEM ALERTS =====")

    check_cpu_alert(cpu)
    check_memory_alert(memory)

    check_disk_alert(ubuntu_disk[0], "Ubuntu")
    check_disk_alert(windows_disk[0], "Windows C:")

    generate_report(cpu, memory, ubuntu_disk, windows_disk)

    logging.info("System monitoring check completed.")
