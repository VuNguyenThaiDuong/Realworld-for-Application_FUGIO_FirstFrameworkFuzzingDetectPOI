#!/bin/bash
# Test if hook file is loaded correctly

echo "[#] Testing hook file..."
echo ""

echo "[#] 1. Check .htaccess:"
if [ -f "/var/www/html/.htaccess" ]; then
    echo "[+] .htaccess exists:"
    cat /var/www/html/.htaccess
    echo ""
else
    echo "[!] .htaccess NOT found"
    echo "[!] Run: sudo ./htaccess.py on"
    exit 1
fi

echo "[#] 2. Check hook file:"
HOOK_FILE=$(grep -oP 'auto_prepend_file \K[^\s]+' /var/www/html/.htaccess)
if [ -f "$HOOK_FILE" ]; then
    echo "[+] Hook file exists: $HOOK_FILE"
    echo "[+] Hook file size: $(wc -l < $HOOK_FILE) lines"
else
    echo "[!] Hook file NOT found: $HOOK_FILE"
    echo "[!] Run: sudo ./run.py vulnerable_app --doc_root=/var/www/html"
    exit 1
fi

echo ""
echo "[#] 3. Test if hook is loaded (check error log for hook activity):"
# Make a request to trigger hook logging
if command -v python3 &> /dev/null; then
    python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1/vulnerable_app/index.php', timeout=5).read()" 2>/dev/null
    sleep 1
    # Check error log for hook activity (look for "count:" or class names)
    if sudo tail -20 /var/log/apache2/error.log 2>/dev/null | grep -qE "count:|User|FileHandler|Config|Logger|Cache|Database"; then
        echo "[+] ✅ Hook is loaded (found hook activity in error log)"
        echo "[+] Hook detected classes:"
        sudo tail -20 /var/log/apache2/error.log 2>/dev/null | grep -E "User|FileHandler|Config|Logger|Cache|Database" | head -6 | sed 's/^/    /'
    else
        echo "[!] ❌ Hook may not be loaded"
        echo "[!] Check Apache error log manually: sudo tail -20 /var/log/apache2/error.log"
    fi
else
    echo "[!] python3 not found, skipping hook test"
    echo "[!] Install python3 or check manually: sudo tail -20 /var/log/apache2/error.log"
fi

echo ""
echo "[#] 4. Test trigger payload:"
if command -v python3 &> /dev/null && [ -f "vulnerable_app/trigger_poc.py" ]; then
    python3 vulnerable_app/trigger_poc.py http://127.0.0.1/vulnerable_app/index.php 2>&1 | head -10
else
    echo "[!] trigger_poc.py not found or python3 not available"
fi

echo ""
echo "[#] 5. Recent Apache error log (hook activity):"
echo "----------------------------------------"
sudo tail -15 /var/log/apache2/error.log 2>/dev/null | grep -E "count:|User|FileHandler|Config|Logger|Cache|Database|r353t|Notice.*hook" | tail -10 || echo "No recent hook activity found"
echo ""
echo "[#] Summary:"
echo "  - .htaccess: $(if [ -f "/var/www/html/.htaccess" ]; then echo "✅ OK"; else echo "❌ Missing"; fi)"
echo "  - Hook file: $(if [ -f "$HOOK_FILE" ]; then echo "✅ OK ($(wc -l < "$HOOK_FILE" 2>/dev/null || echo 0) lines)"; else echo "❌ Missing"; fi)"
echo "  - Hook activity: $(if sudo tail -20 /var/log/apache2/error.log 2>/dev/null | grep -qE "count:|User|FileHandler"; then echo "✅ Active"; else echo "❌ Not detected"; fi)"

