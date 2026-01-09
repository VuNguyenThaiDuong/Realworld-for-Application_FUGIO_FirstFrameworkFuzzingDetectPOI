#!/bin/bash
# Script tự động chạy FUGIO từng bước

set -e  # Exit on error

FUGIO_ROOT=$(dirname "$0")
cd "$FUGIO_ROOT"

echo "=========================================="
echo "  FUGIO Setup & Run - Step by Step"
echo "=========================================="
echo ""

# Step 1: Check environment
echo "[Step 1/8] Checking environment..."
php -v | grep -q "PHP 7" && echo "[+] PHP 7.x found" || { echo "[!] Need PHP 7.x"; exit 1; }
sudo docker ps | grep -q rabbitmq && echo "[+] RabbitMQ is running" || { echo "[!] RabbitMQ not running. Start with: sudo docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:management"; exit 1; }
echo ""

# Step 2: Deploy app
echo "[Step 2/8] Deploying vulnerable_app..."
if [ ! -d "/var/www/html/vulnerable_app" ]; then
    echo "[#] Copying app to /var/www/html/..."
    sudo cp -r vulnerable_app /var/www/html/
    sudo chown -R www-data:www-data /var/www/html/vulnerable_app
    sudo chmod -R 755 /var/www/html/vulnerable_app
    echo "[+] App deployed"
else
    echo "[+] App already deployed"
fi
echo ""

# Step 3: Check hook file
echo "[Step 3/8] Checking hook file..."
if [ ! -f "Files/hook_sensitive_functions.php" ]; then
    echo "[!] Hook file not found. Run FUGIO once to generate it:"
    echo "    sudo ./run_FUGIO_72.sh vulnerable_app --doc_root=/var/www/html"
    echo "    (Press Ctrl+C after seeing '[#] Exploitable!')"
    read -p "Press Enter after hook file is created..."
else
    echo "[+] Hook file exists"
fi
echo ""

# Step 4: Create .htaccess
echo "[Step 4/8] Creating .htaccess..."
if [ ! -f "/var/www/html/.htaccess" ]; then
    HOOK_FILE="$(pwd)/Files/hook_sensitive_functions.php"
    sudo bash -c "echo 'php_value auto_prepend_file $HOOK_FILE' > /var/www/html/.htaccess"
    echo "[+] .htaccess created"
else
    echo "[+] .htaccess already exists"
fi
echo ""

# Step 5: Check Apache AllowOverride
echo "[Step 5/8] Checking Apache configuration..."
if ! grep -q "AllowOverride All" /etc/apache2/sites-available/000-default.conf 2>/dev/null; then
    echo "[!] AllowOverride All not found in Apache config"
    echo "[!] Add this to /etc/apache2/sites-available/000-default.conf:"
    echo "    <Directory /var/www/html>"
    echo "        AllowOverride All"
    echo "    </Directory>"
    echo "[!] Then run: sudo systemctl restart apache2"
    read -p "Press Enter after fixing Apache config..."
else
    echo "[+] Apache config OK"
fi
echo ""

# Step 6: Restart Apache
echo "[Step 6/8] Restarting Apache..."
sudo systemctl restart apache2
echo "[+] Apache restarted"
echo ""

# Step 7: Test hook
echo "[Step 7/8] Testing hook file..."
sleep 2
if curl -s http://127.0.0.1/vulnerable_app/index.php | grep -q "r353t"; then
    echo "[+] Hook file is loaded"
else
    echo "[!] Hook file may not be loaded"
    echo "[!] Check: sudo tail -20 /var/log/apache2/error.log"
fi
echo ""

# Step 8: Run FUGIO
echo "[Step 8/8] Starting FUGIO..."
echo ""
echo "=========================================="
echo "  FUGIO is starting..."
echo "  In another terminal, run:"
echo "    python3 vulnerable_app/trigger_poc.py http://127.0.0.1/vulnerable_app/index.php"
echo "=========================================="
echo ""

sudo ./run_FUGIO_72.sh vulnerable_app --doc_root=/var/www/html


