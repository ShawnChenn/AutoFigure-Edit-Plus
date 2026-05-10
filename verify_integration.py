#!/usr/bin/env python
"""Quick verification script for icon search integration"""

import sys
import subprocess

def check_syntax():
    """Check Python syntax"""
    print("1️⃣ Checking Python syntax...")
    for file in ["autofigure2.py", "icon_search.py"]:
        try:
            compile(open(file).read(), file, 'exec')
            print(f"   ✅ {file}")
        except SyntaxError as e:
            print(f"   ❌ {file}: {e}")
            return False
    return True

def check_imports():
    """Check that imports work"""
    print("\n2️⃣ Checking imports...")
    try:
        sys.path.insert(0, '.')
        import autofigure2
        print("   ✅ autofigure2 imports")
        
        if autofigure2.HAS_ICON_SEARCH:
            print("   ✅ icon_search module available")
        else:
            print("   ⚠️  icon_search dependencies not installed (expected if CLIP not installed)")
            
        return True
    except Exception as e:
        print(f"   ❌ Import error: {e}")
        return False

def check_cli_args():
    """Check that CLI arguments are present"""
    print("\n3️⃣ Checking CLI arguments...")
    try:
        result = subprocess.run(
            [sys.executable, "autofigure2.py", "--help"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        help_text = result.stdout + result.stderr
        
        required_args = [
            "--enable_icon_search",
            "--disable_icon_search",
            "--enable_iconfinder",
            "--iconfinder_api_key",
            "--icon_search_top_k"
        ]
        
        all_present = True
        for arg in required_args:
            if arg in help_text:
                print(f"   ✅ {arg}")
            else:
                print(f"   ❌ {arg} NOT FOUND")
                all_present = False
                
        return all_present
    except Exception as e:
        print(f"   ❌ Error checking CLI: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("Icon Search Integration Verification")
    print("=" * 60)
    print()
    
    results = []
    results.append(("Syntax Check", check_syntax()))
    results.append(("Imports Check", check_imports()))
    results.append(("CLI Arguments Check", check_cli_args()))
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! Icon search integration is complete.")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
