#!/bin/bash
# Script to identify which USB device is which

echo "=========================================="
echo "  USB Device Identifier"
echo "=========================================="
echo ""

for port in /dev/ttyUSB*; do
    if [ -e "$port" ]; then
        echo "----------------------------------------"
        echo "Checking: $port"
        echo "----------------------------------------"
        
        # Get device info
        udevadm info -a -n $port | grep -E "ATTRS{idVendor}|ATTRS{idProduct}|ATTRS{manufacturer}|ATTRS{product}" | head -4
        
        echo ""
        
        # Try to read device info
        if [ -r "$port" ]; then
            echo "Status: Readable ✓"
        else
            echo "Status: Not readable (run: sudo chmod 666 $port)"
        fi
        
        echo ""
    fi
done

echo "=========================================="
echo "Common Device IDs:"
echo "  ESP32: Vendor=1a86 or 10c4"
echo "  RPLIDAR: Vendor=10c4 (Silicon Labs)"
echo "=========================================="
