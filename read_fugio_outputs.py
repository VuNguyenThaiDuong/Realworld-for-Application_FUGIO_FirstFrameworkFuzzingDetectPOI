#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to read and display FUGIO output files

Usage:
    python3 read_fugio_outputs.py [target_app]
    
Example:
    python3 read_fugio_outputs.py vulnerable_app
"""

import os
import sys
import pickle
import json
from pathlib import Path
from datetime import datetime

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_section(title):
    """Print a section header"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{title:^70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*70}{Colors.END}\n")

def print_info(label, value):
    """Print formatted info"""
    print(f"{Colors.CYAN}{label:30}{Colors.END}: {Colors.GREEN}{value}{Colors.END}")

def find_dump_file(target):
    """Find dump file for static analysis"""
    dump_dir = Path("Files/dump_files")
    if not dump_dir.exists():
        return None
    
    # Convert target path to dump filename format
    dump_name = target.replace('/', '.').replace('\\', '.')
    if dump_name.startswith('.'):
        dump_name = dump_name[1:]
    dump_file = dump_dir / f"{dump_name}.dump"
    
    if dump_file.exists():
        return dump_file
    return None

def read_static_analysis_dump(dump_file):
    """Read and display static analysis dump file"""
    print_section("1. STATIC ANALYZER OUTPUT (Phân tích tĩnh)")
    
    if not dump_file or not dump_file.exists():
        print(f"{Colors.RED}[!] Dump file not found: {dump_file}{Colors.END}")
        print(f"{Colors.YELLOW}    Run FUGIO first to generate dump file{Colors.END}")
        return None
    
    print_info("Dump file", str(dump_file))
    
    try:
        with open(dump_file, 'rb') as f:
            target_file_list = pickle.load(f)
        
        print_info("Total files analyzed", len(target_file_list))
        
        total_classes = 0
        total_methods = 0
        total_functions = 0
        
        print(f"\n{Colors.BOLD}Files and Classes:{Colors.END}")
        for file_name, file_obj in list(target_file_list.items())[:10]:  # Show first 10
            print(f"\n  {Colors.BLUE}📄 {file_name}{Colors.END}")
            
            if hasattr(file_obj, 'class_list'):
                for class_name, class_obj in file_obj.class_list.items():
                    total_classes += 1
                    method_count = len(class_obj.method_list) if hasattr(class_obj, 'method_list') else 0
                    total_methods += method_count
                    print(f"    └─ {Colors.GREEN}Class: {class_name}{Colors.END} ({method_count} methods)")
            
            if hasattr(file_obj, 'func_list'):
                func_count = len(file_obj.func_list)
                total_functions += func_count
                if func_count > 0:
                    print(f"    └─ {Colors.YELLOW}Functions: {func_count}{Colors.END}")
        
        if len(target_file_list) > 10:
            print(f"\n  ... and {len(target_file_list) - 10} more files")
        
        print(f"\n{Colors.BOLD}Summary:{Colors.END}")
        print_info("Total classes", total_classes)
        print_info("Total methods", total_methods)
        print_info("Total functions", total_functions)
        
        return target_file_list
        
    except Exception as e:
        print(f"{Colors.RED}[!] Error reading dump file: {e}{Colors.END}")
        return None

def find_fuzzing_dir(target):
    """Find fuzzing directory for the target"""
    fuzz_dir = Path("Files/fuzzing")
    if not fuzz_dir.exists():
        return None
    
    # Find directories matching target pattern
    target_pattern = target.replace('/', '.').replace('\\', '.')
    if target_pattern.startswith('.'):
        target_pattern = target_pattern[1:]
    
    matching_dirs = []
    for item in fuzz_dir.iterdir():
        if item.is_dir() and target_pattern in item.name:
            matching_dirs.append(item)
    
    # Return most recent one
    if matching_dirs:
        return sorted(matching_dirs, key=lambda x: x.stat().st_mtime, reverse=True)[0]
    
    return None

def read_put_files(fuzz_dir):
    """Read PUT (Program Under Test) files"""
    print_section("2. PUT FILES (Program Under Test)")
    
    if not fuzz_dir:
        print(f"{Colors.RED}[!] Fuzzing directory not found{Colors.END}")
        return None
    
    put_dir = fuzz_dir / "PUT"
    if not put_dir.exists():
        print(f"{Colors.RED}[!] PUT directory not found: {put_dir}{Colors.END}")
        return None
    
    print_info("PUT directory", str(put_dir))
    
    put_head = put_dir / "put-head.php"
    put_body = put_dir / "put-body.php"
    inst_put = put_dir / "inst_PUT.php"
    
    files_found = []
    
    if put_head.exists():
        files_found.append(("put-head.php", put_head))
        size = put_head.stat().st_size
        print_info("put-head.php", f"{size:,} bytes")
    
    if put_body.exists():
        files_found.append(("put-body.php", put_body))
        size = put_body.stat().st_size
        print_info("put-body.php", f"{size:,} bytes")
        
        # Show preview
        print(f"\n{Colors.BOLD}Preview of put-body.php (first 20 lines):{Colors.END}")
        try:
            with open(put_body, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()[:20]
                for i, line in enumerate(lines, 1):
                    print(f"  {i:3}: {line.rstrip()}")
            if len(lines) == 20:
                print(f"  ... (file continues)")
        except Exception as e:
            print(f"  {Colors.RED}Error reading file: {e}{Colors.END}")
    
    if inst_put.exists():
        files_found.append(("inst_PUT.php", inst_put))
        size = inst_put.stat().st_size
        print_info("inst_PUT.php", f"{size:,} bytes")
    
    return files_found

def read_pop_chains(fuzz_dir):
    """Read POP chain files"""
    print_section("3. POP CHAIN IDENTIFIER OUTPUT (Chuỗi POP)")
    
    if not fuzz_dir:
        print(f"{Colors.RED}[!] Fuzzing directory not found{Colors.END}")
        return []
    
    put_dir = fuzz_dir / "PUT"
    if not put_dir.exists():
        print(f"{Colors.RED}[!] PUT directory not found{Colors.END}")
        return []
    
    # Find all .chain files
    chain_files = list(put_dir.glob("proc*.chain"))
    
    if not chain_files:
        print(f"{Colors.YELLOW}[!] No chain files found{Colors.END}")
        print(f"    Chain files should be named: procX_X_X_X_X_X.chain")
        return []
    
    print_info("Total chains found", len(chain_files))
    
    # Sort by modification time (newest first)
    chain_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    
    print(f"\n{Colors.BOLD}Chain Files:{Colors.END}")
    for i, chain_file in enumerate(chain_files[:10], 1):  # Show first 10
        size = chain_file.stat().st_size
        mtime = datetime.fromtimestamp(chain_file.stat().st_mtime)
        
        # Parse filename: proc{proc_id}_{chain_id}_{len}_{depth}_{idx}_{no_this}.chain
        parts = chain_file.stem.split('_')
        if len(parts) >= 6:
            proc_id = parts[0].replace('proc', '')
            chain_id = parts[1]
            chain_len = parts[2]
            depth = parts[3]
            idx = parts[4]
            no_this = parts[5]
            
            print(f"\n  {Colors.BLUE}[{i}] {chain_file.name}{Colors.END}")
            print(f"      Size: {size:,} bytes | Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"      Proc ID: {proc_id} | Chain ID: {chain_id}")
            print(f"      Length: {chain_len} | Depth: {depth} | Index: {idx} | No-this: {no_this}")
            
            # Show preview of chain content
            try:
                with open(chain_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    lines = content.split('\n')[:15]
                    print(f"      {Colors.CYAN}Preview:{Colors.END}")
                    for line in lines[:5]:
                        if line.strip():
                            print(f"        {line[:80]}")
                    if len(lines) > 5:
                        print(f"        ... ({len(lines)-5} more lines)")
            except Exception as e:
                print(f"      {Colors.RED}Error reading: {e}{Colors.END}")
        else:
            print(f"  {Colors.BLUE}[{i}] {chain_file.name}{Colors.END} ({size:,} bytes)")
    
    if len(chain_files) > 10:
        print(f"\n  ... and {len(chain_files) - 10} more chain files")
    
    return chain_files

def read_exploits(fuzz_dir):
    """Read exploit files (PROBABLY_EXPLOITABLE and EXPLOITABLE)"""
    print_section("4. POP CHAIN FUZZER OUTPUT (Exploit Objects)")
    
    if not fuzz_dir:
        print(f"{Colors.RED}[!] Fuzzing directory not found{Colors.END}")
        return {}
    
    put_dir = fuzz_dir / "PUT"
    if not put_dir.exists():
        print(f"{Colors.RED}[!] PUT directory not found{Colors.END}")
        return {}
    
    probably_dir = put_dir / "PROBABLY_EXPLOITABLE"
    exploitable_dir = put_dir / "EXPLOITABLE"
    
    results = {
        'probably': [],
        'exploitable': []
    }
    
    if probably_dir.exists():
        probably_files = list(probably_dir.glob("*"))
        results['probably'] = probably_files
        print_info("PROBABLY_EXPLOITABLE", f"{len(probably_files)} files")
        
        if probably_files:
            print(f"\n{Colors.BOLD}Probably Exploitable Files:{Colors.END}")
            for i, exp_file in enumerate(probably_files[:5], 1):
                size = exp_file.stat().st_size
                mtime = datetime.fromtimestamp(exp_file.stat().st_mtime)
                print(f"  {Colors.YELLOW}[{i}] {exp_file.name}{Colors.END}")
                print(f"      Size: {size:,} bytes | Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print(f"{Colors.YELLOW}[!] PROBABLY_EXPLOITABLE directory not found{Colors.END}")
    
    if exploitable_dir.exists():
        exploitable_files = list(exploitable_dir.glob("*"))
        results['exploitable'] = exploitable_files
        print_info("EXPLOITABLE", f"{len(exploitable_files)} files")
        
        if exploitable_files:
            print(f"\n{Colors.BOLD}Exploitable Files (Success!):{Colors.END}")
            for i, exp_file in enumerate(exploitable_files[:5], 1):
                size = exp_file.stat().st_size
                mtime = datetime.fromtimestamp(exp_file.stat().st_mtime)
                print(f"  {Colors.GREEN}[{i}] {exp_file.name}{Colors.END}")
                print(f"      Size: {size:,} bytes | Modified: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Show preview
                try:
                    with open(exp_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        lines = content.split('\n')[:10]
                        print(f"      {Colors.CYAN}Preview:{Colors.END}")
                        for line in lines[:5]:
                            if line.strip() and not line.strip().startswith('<?php'):
                                print(f"        {line[:80]}")
                except Exception as e:
                    pass
    else:
        print(f"{Colors.YELLOW}[!] EXPLOITABLE directory not found{Colors.END}")
        print(f"    This means no successful exploits were found yet")
    
    return results

def read_dynamic_analysis_output():
    """Read dynamic analysis output (from RabbitMQ/hooks)"""
    print_section("5. DYNAMIC ANALYZER OUTPUT (Phân tích động)")
    
    hook_file = Path("Files/hook_sensitive_functions.php")
    if hook_file.exists():
        print_info("Hook file", str(hook_file))
        size = hook_file.stat().st_size
        print_info("Hook file size", f"{size:,} bytes")
        
        print(f"\n{Colors.BOLD}Note:{Colors.END}")
        print("  Dynamic analysis data is sent to RabbitMQ during runtime.")
        print("  Check Apache error log for hook activity:")
        print(f"    {Colors.CYAN}sudo tail -f /var/log/apache2/error.log{Colors.END}")
    else:
        print(f"{Colors.YELLOW}[!] Hook file not found{Colors.END}")
        print("  Run FUGIO first to generate hook file")

def read_poi_detector_output():
    """Read POI detector output"""
    print_section("6. POI DETECTOR OUTPUT (Phát hiện lỗ hổng Object Injection)")
    
    print(f"{Colors.BOLD}Note:{Colors.END}")
    print("  POI detection happens during:")
    print("  1. Static analysis: Finding unserialize() calls")
    print("  2. Dynamic analysis: Detecting trigger payload 'dummy_class_r353t'")
    print("  3. Chain generation: Building chains from magic methods to sinks")
    
    print(f"\n{Colors.BOLD}Detection Points:{Colors.END}")
    print("  - Check terminal output when running ./run.py")
    print("  - Look for: '[#] Exploitable! - Injected Function: unserialize()'")
    print("  - Check Apache error log for hook detections")

def main():
    """Main function"""
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("="*70)
    print("FUGIO OUTPUT READER".center(70))
    print("Read FUGIO output files for each step".center(70))
    print("="*70)
    print(f"{Colors.END}")
    
    # Get target from argument or use default
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = "vulnerable_app"
    
    print(f"\n{Colors.BOLD}Target application:{Colors.END} {Colors.GREEN}{target}{Colors.END}\n")
    
    # 1. Static Analyzer Output
    dump_file = find_dump_file(target)
    static_data = read_static_analysis_dump(dump_file)
    
    # 2. PUT Files
    fuzz_dir = find_fuzzing_dir(target)
    if fuzz_dir:
        print_info("Fuzzing directory", str(fuzz_dir))
    put_files = read_put_files(fuzz_dir)
    
    # 3. POP Chains
    chain_files = read_pop_chains(fuzz_dir)
    
    # 4. Exploits
    exploit_files = read_exploits(fuzz_dir)
    
    # 5. Dynamic Analyzer Output
    read_dynamic_analysis_output()
    
    # 6. POI Detector Output
    read_poi_detector_output()
    
    # Summary
    print_section("SUMMARY")
    print(f"{Colors.BOLD}Output Locations:{Colors.END}\n")
    print(f"  1. Static Analysis:    {Colors.CYAN}Files/dump_files/{target.replace('/', '.')}.dump{Colors.END}")
    print(f"  2. PUT Files:          {Colors.CYAN}Files/fuzzing/[timestamp]/PUT/{Colors.END}")
    print(f"  3. POP Chains:         {Colors.CYAN}Files/fuzzing/[timestamp]/PUT/proc*.chain{Colors.END}")
    print(f"  4. Exploits:           {Colors.CYAN}Files/fuzzing/[timestamp]/PUT/EXPLOITABLE/{Colors.END}")
    print(f"  5. Dynamic Analysis:   {Colors.CYAN}RabbitMQ + Apache error log{Colors.END}")
    print(f"  6. POI Detection:      {Colors.CYAN}Terminal output + error log{Colors.END}")
    
    print(f"\n{Colors.BOLD}How to read files:{Colors.END}\n")
    print(f"  • Dump files (.dump):     {Colors.YELLOW}Use pickle.load() in Python{Colors.END}")
    print(f"  • Chain files (.chain):   {Colors.YELLOW}PHP code - readable text{Colors.END}")
    print(f"  • Exploit files:          {Colors.YELLOW}PHP serialized objects - readable{Colors.END}")
    print(f"  • PUT files (.php):       {Colors.YELLOW}PHP code - readable text{Colors.END}")
    
    print(f"\n{Colors.GREEN}✓ Done!{Colors.END}\n")

if __name__ == '__main__':
    main()

