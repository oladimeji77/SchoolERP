import psutil

# CPU
print("CPU Count:", psutil.cpu_count(logical=True))
print("CPU Usage:", psutil.cpu_percent(interval=1), "%")

# Memory
memory = psutil.virtual_memory()
print("Total Memory:", memory.total / (1024**3), "GB")
print("Available Memory:", memory.available / (1024**3), "GB")

# Disk / Storage
disk = psutil.disk_usage('/')
print("Total Disk:", disk.total / (1024**3), "GB")
print("Used Disk:", disk.used / (1024**3), "GB")
print("Free Disk:", disk.free / (1024**3), "GB")