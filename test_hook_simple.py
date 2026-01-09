#!/usr/bin/env python3
# Simple test script for hook file (no curl needed)

import urllib.request
import urllib.parse
import sys

def test_hook_loaded():
    """Test if hook file is loaded by checking for 'r353t' in response"""
    try:
        url = "http://127.0.0.1/vulnerable_app/index.php"
        response = urllib.request.urlopen(url, timeout=5)
        content = response.read().decode('utf-8', errors='ignore')
        
        if 'r353t' in content:
            print("[+] ✅ Hook is loaded (found 'r353t' in response)")
            return True
        else:
            print("[!] ❌ Hook may not be loaded")
            print("[!] Response preview:", content[:200])
            return False
    except Exception as e:
        print("[!] Error testing hook: {}".format(str(e)))
        return False

def test_trigger():
    """Test trigger payload"""
    try:
        url = "http://127.0.0.1/vulnerable_app/index.php"
        data = urllib.parse.urlencode({
            'data': 'TzoxNzoiZHVtbXlfY2xhc3NfcjM1M3QiOjE6e3M6MTI6InVzZWRfbWV0aG9kcyI7YTowOnt9fQ=='
        }).encode()
        
        req = urllib.request.Request(url, data=data, method='POST')
        response = urllib.request.urlopen(req, timeout=5)
        content = response.read().decode('utf-8', errors='ignore')
        
        print("[+] Trigger sent")
        print("[+] Status code: {}".format(response.getcode()))
        print("[+] Response: {}".format(content[:200]))
        
        if "Unserialize successful" in content:
            print("[+] ✅ POI vulnerability triggered!")
        elif response.getcode() == 500:
            print("[!] ❌ Server Error (500)")
            print("[!] Check: sudo tail -20 /var/log/apache2/error.log")
        else:
            print("[!] Unexpected response")
            
    except Exception as e:
        print("[!] Error triggering: {}".format(str(e)))

if __name__ == '__main__':
    print("[#] Testing hook file...")
    print("")
    
    print("[#] 1. Testing if hook is loaded:")
    test_hook_loaded()
    print("")
    
    print("[#] 2. Testing trigger payload:")
    test_trigger()
    print("")
    
    print("[#] 3. Check Apache error log:")
    print("    sudo tail -20 /var/log/apache2/error.log")


