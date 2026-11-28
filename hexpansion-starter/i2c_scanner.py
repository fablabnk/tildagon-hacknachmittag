# Run this directly via: mpremote run hexpansion-starter/i2c_scanner.py
# Scans Hexpansion ports 1-6 for I2C devices!

from system.hexpansion.config import HexpansionConfig
from machine import I2C

print("Scanning Tildagon Hexpansion Ports (1-6) for I2C devices...")
for port in range(1, 7):
    try:
        cfg = HexpansionConfig(port)
        i2c = I2C(port, scl=cfg.pin[0], sda=cfg.pin[1], freq=100000)
        devices = i2c.scan()
        if devices:
            hex_addrs = [hex(d) for d in devices]
            print(f"Port {port}: Found I2C device(s) at {hex_addrs}")
        else:
            print(f"Port {port}: No I2C devices found")
    except Exception as e:
        print(f"Port {port}: Error -> {e}")
