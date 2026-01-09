#!/bin/bash
# Debug script for 500 error

echo "[#] Debugging 500 error..."
echo ""

echo "[#] 1. Checking Apache error log (last 20 lines):"
echo "----------------------------------------"
sudo tail -20 /var/log/apache2/error.log
echo ""

echo "[#] 2. Testing PHP syntax:"
echo "----------------------------------------"
php -l /var/www/html/vulnerable_app/index.php
echo ""

echo "[#] 3. Testing with curl (showing full response):"
echo "----------------------------------------"
curl -v -X POST http://127.0.0.1/vulnerable_app/index.php \
  -d "data=TzoxNzoiZHVtbXlfY2xhc3NfcjM1M3QiOjE6e3M6MTI6InVzZWRfbWV0aG9kcyI7YTowOnt9fQ==" 2>&1 | tail -30
echo ""

echo "[#] 4. Checking if hook file exists:"
echo "----------------------------------------"
if [ -f "/var/www/html/.htaccess" ]; then
    echo "[+] .htaccess exists:"
    cat /var/www/html/.htaccess
    echo ""
    HOOK_FILE=$(grep -oP 'auto_prepend_file \K[^\s]+' /var/www/html/.htaccess)
    if [ -f "$HOOK_FILE" ]; then
        echo "[+] Hook file exists: $HOOK_FILE"
    else
        echo "[!] Hook file NOT found: $HOOK_FILE"
    fi
else
    echo "[!] .htaccess not found"
fi
echo ""

echo "[#] 5. Testing PHP directly (bypass web server):"
echo "----------------------------------------"
cd /var/www/html/vulnerable_app
echo '<?php
$_POST["data"] = "TzoxNzoiZHVtbXlfY2xhc3NfcjM1M3QiOjE6e3M6MTI6InVzZWRfbWV0aG9kcyI7YTowOnt9fQ==";
$_SERVER["REQUEST_METHOD"] = "POST";
include "index.php";
' | php
echo ""

echo "[#] Debug complete!"

