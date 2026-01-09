#!/bin/bash
# Script to run FUGIO and automatically trigger POI

BASEDIR=$(dirname "$0")
TARGET="vulnerable_app"
DOC_ROOT="/var/www/html"
HOSTIP=172.17.0.1

echo "=========================================="
echo "  FUGIO POI Detection Test"
echo "=========================================="
echo ""
echo "[Step 1/3] Starting FUGIO..."
echo "  Target: $TARGET"
echo "  Doc Root: $DOC_ROOT"
echo "  RabbitMQ IP: $HOSTIP"
echo ""
echo "[!] FUGIO will start and wait for POI trigger..."
echo "[!] In 5 seconds, we will automatically trigger POI"
echo ""

# Start FUGIO in background
sudo $BASEDIR/run.py --rabbitmq_ip=$HOSTIP --php_ver=7 $TARGET --doc_root=$DOC_ROOT &
FUGIO_PID=$!

echo "[+] FUGIO started (PID: $FUGIO_PID)"
echo ""

# Wait a bit for FUGIO to initialize
echo "[Step 2/3] Waiting for FUGIO to initialize..."
sleep 5

# Check if FUGIO is still running
if ! kill -0 $FUGIO_PID 2>/dev/null; then
    echo "[!] FUGIO process died. Check for errors above."
    exit 1
fi

echo "[Step 3/3] Triggering POI vulnerability..."
echo "  URL: http://127.0.0.1/vulnerable_app/index.php"
echo ""

# Trigger POI
if [ -f "$BASEDIR/vulnerable_app/trigger_poc.py" ]; then
    python3 $BASEDIR/vulnerable_app/trigger_poc.py http://127.0.0.1/vulnerable_app/index.php
else
    echo "[!] trigger_poc.py not found"
    echo "[!] Manual trigger:"
    echo "    python3 vulnerable_app/trigger_poc.py http://127.0.0.1/vulnerable_app/index.php"
fi

echo ""
echo "=========================================="
echo "  FUGIO is running in background"
echo "  PID: $FUGIO_PID"
echo ""
echo "  To stop FUGIO:"
echo "    sudo kill $FUGIO_PID"
echo ""
echo "  To view FUGIO output:"
echo "    sudo tail -f /var/log/apache2/error.log"
echo "=========================================="
echo ""
echo "[!] FUGIO will continue running and analyzing..."
echo "[!] Check the terminal where you started this script for FUGIO output"
echo "[!] Or check: Files/fuzzing/ for results"
echo ""

# Wait for user to stop
echo "Press Ctrl+C to stop FUGIO..."
wait $FUGIO_PID

