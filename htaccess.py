#!/usr/bin/python3

import os
import sys

# Get FUGIO root directory (where this script is located)
FUGIO_ROOT = os.path.dirname(os.path.realpath(__file__))
HOOK_FILE = os.path.join(FUGIO_ROOT, "Files/hook_sensitive_functions.php")

# Default doc_root, can be overridden by environment variable or argument
DEFAULT_DOC_ROOT = "/var/www/html"

def get_doc_root():
    """Get document root from environment variable or use default"""
    doc_root = os.environ.get('FUGIO_DOC_ROOT', DEFAULT_DOC_ROOT)
    # Also check if passed as argument
    if len(sys.argv) >= 3:
        doc_root = sys.argv[2]
    return doc_root

if len(sys.argv) < 2:
    print("[Usage] {} [on/off] [doc_root]".format(sys.argv[0]))
    print("  doc_root: Document root path (default: {})".format(DEFAULT_DOC_ROOT))
    print("  Or set FUGIO_DOC_ROOT environment variable")
    sys.exit()

doc_root = get_doc_root()
htaccess_path = os.path.join(doc_root, ".htaccess")

if sys.argv[1] == "on":
    # Check if hook file exists
    if not os.path.exists(HOOK_FILE):
        print("[!] Warning: Hook file not found at: {}".format(HOOK_FILE))
        print("[!] FUGIO will create it when you run ./run.py")
    
    # Create .htaccess content
    htaccess_content = 'php_value auto_prepend_file {}\n'.format(HOOK_FILE)
    
    # Create directory if it doesn't exist
    if not os.path.exists(doc_root):
        print("[!] Document root does not exist: {}".format(doc_root))
        print("[!] Creating directory...")
        try:
            os.makedirs(doc_root, exist_ok=True)
        except PermissionError:
            print("[!] Error: Permission denied. Try running with sudo or check permissions.")
            sys.exit(1)
    
    # Write .htaccess file
    try:
        with open(htaccess_path, 'w') as f:
            f.write(htaccess_content)
        print("[+] Created .htaccess at: {}".format(htaccess_path))
        print("[+] Hook file path: {}".format(HOOK_FILE))
    except PermissionError:
        print("[!] Error: Permission denied. Try running with sudo:")
        print("    sudo {} on {}".format(sys.argv[0], doc_root))
        sys.exit(1)
        
elif sys.argv[1] == "off":
    if os.path.exists(htaccess_path):
        try:
            os.remove(htaccess_path)
            print("[+] Removed .htaccess from: {}".format(htaccess_path))
        except PermissionError:
            print("[!] Error: Permission denied. Try running with sudo:")
            print("    sudo {} off {}".format(sys.argv[0], doc_root))
            sys.exit(1)
    else:
        print("[!] .htaccess not found at: {}".format(htaccess_path))
else:
    print("[Usage] {} [on/off] [doc_root]".format(sys.argv[0]))
    print("  doc_root: Document root path (default: {})".format(DEFAULT_DOC_ROOT))



