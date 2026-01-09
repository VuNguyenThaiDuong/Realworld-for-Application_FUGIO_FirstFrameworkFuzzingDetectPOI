#!/bin/bash
# Check PUT files to see if classes are included

echo "[#] Checking PUT files..."
echo ""

# Find latest PUT directory
LATEST_PUT=$(find Files/fuzzing -type d -name "PUT" | sort | tail -1)
if [ -z "$LATEST_PUT" ]; then
    echo "[!] No PUT files found"
    exit 1
fi

echo "[+] Latest PUT directory: $LATEST_PUT"
echo ""

# Check put-head.php
if [ -f "$LATEST_PUT/put-head.php" ]; then
    echo "[#] put-head.php:"
    echo "  Size: $(wc -l < "$LATEST_PUT/put-head.php") lines"
    echo "  Contains classes:"
    grep -i "class User\|class FileHandler\|class Config\|class Logger\|class Cache\|class Database" "$LATEST_PUT/put-head.php" | head -10 || echo "    No classes found"
    echo ""
else
    echo "[!] put-head.php not found"
fi

# Check put-body.php
if [ -f "$LATEST_PUT/put-body.php" ]; then
    echo "[#] put-body.php:"
    echo "  Size: $(wc -l < "$LATEST_PUT/put-body.php") lines"
    echo "  Contains classes:"
    grep -i "class User\|class FileHandler\|class Config\|class Logger\|class Cache\|class Database" "$LATEST_PUT/put-body.php" | head -10 || echo "    No classes found"
    echo ""
    echo "  Contains sink functions:"
    grep -i "file_get_contents\|file_put_contents\|shell_exec\|system\|exec\|eval" "$LATEST_PUT/put-body.php" | head -10 || echo "    No sink functions found"
    echo ""
else
    echo "[!] put-body.php not found"
fi

# Check inst_PUT.php
if [ -f "$LATEST_PUT/inst_PUT.php" ]; then
    echo "[#] inst_PUT.php:"
    echo "  Size: $(wc -l < "$LATEST_PUT/inst_PUT.php") lines"
    echo "  Contains classes:"
    grep -i "class User\|class FileHandler\|class Config\|class Logger\|class Cache\|class Database" "$LATEST_PUT/inst_PUT.php" | head -10 || echo "    No classes found"
    echo ""
else
    echo "[!] inst_PUT.php not found"
fi

# Check source file
echo "[#] Source file (vulnerable_app/index.php):"
if [ -f "vulnerable_app/index.php" ]; then
    echo "  Contains classes:"
    grep -i "^class " vulnerable_app/index.php | head -10
    echo ""
    echo "  Contains sink functions:"
    grep -i "file_get_contents\|file_put_contents" vulnerable_app/index.php | head -10
else
    echo "[!] vulnerable_app/index.php not found"
fi

