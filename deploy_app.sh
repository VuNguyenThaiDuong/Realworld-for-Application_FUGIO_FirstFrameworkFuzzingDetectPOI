#!/bin/bash
# Script to deploy vulnerable_app to web server document root

FUGIO_ROOT=$(dirname "$0")
VULN_APP="$FUGIO_ROOT/vulnerable_app"
DOC_ROOT="${1:-/var/www/html}"
TARGET="$DOC_ROOT/vulnerable_app"

echo "[#] Deploying vulnerable_app to web server..."
echo "[#] Source: $VULN_APP"
echo "[#] Target: $TARGET"

# Check if source exists
if [ ! -d "$VULN_APP" ]; then
    echo "[!] Error: Source directory not found: $VULN_APP"
    exit 1
fi

# Check if doc_root exists
if [ ! -d "$DOC_ROOT" ]; then
    echo "[!] Document root does not exist: $DOC_ROOT"
    echo "[!] Creating directory..."
    sudo mkdir -p "$DOC_ROOT" || {
        echo "[!] Error: Cannot create $DOC_ROOT"
        exit 1
    }
fi

# Copy app
echo "[#] Copying files..."
sudo cp -r "$VULN_APP" "$DOC_ROOT/" || {
    echo "[!] Error: Cannot copy files. Try running with sudo:"
    echo "    sudo $0 $DOC_ROOT"
    exit 1
}

# Set permissions
echo "[#] Setting permissions..."
sudo chown -R www-data:www-data "$TARGET" 2>/dev/null || sudo chown -R $USER:$USER "$TARGET"
sudo chmod -R 755 "$TARGET"

echo "[+] ✅ Deployed successfully!"
echo "[+] App is now available at:"
echo "[+]   http://localhost/vulnerable_app/index.php"
echo "[+]   http://127.0.0.1/vulnerable_app/index.php"
echo ""
echo "[#] Usage: $0 [doc_root]"
echo "[#]   doc_root: Document root path (default: /var/www/html)"

