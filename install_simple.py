#!/usr/bin/env python3
"""
LinkedMind Simple Installation Script
Installs only the essential packages without problematic dependencies
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a single package with error handling"""
    try:
        print(f"📦 Installing {package}...")
        # Try with --user flag first
        result = subprocess.run([sys.executable, "-m", "pip", "install", "--user", package], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {package} installed successfully!")
            return True
        
        # If --user fails, try without it
        print(f"⚠️  Retrying {package} without --user flag...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", package], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {package} installed successfully!")
            return True
        
        # If both fail, try with --no-deps
        print(f"⚠️  Retrying {package} with --no-deps...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps", package], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {package} installed successfully!")
            return True
            
        print(f"❌ Failed to install {package}")
        print(f"Error: {result.stderr}")
        return False
        
    except Exception as e:
        print(f"❌ Exception installing {package}: {e}")
        return False

def main():
    """Main installation function"""
    print("🧠 LinkedMind Simple Installation")
    print("=" * 40)
    
    # Essential packages only - with fallback versions
    essential_packages = [
        "Flask>=2.0.0",
        "Flask-CORS>=3.0.0", 
        "PyPDF2>=2.0.0",
        "pandas>=1.3.0",
        "numpy>=1.20.0",
        "scikit-learn>=1.0.0",
        "nltk>=3.6.0",
        "joblib>=1.0.0",
        "Werkzeug>=2.0.0"
    ]
    
    print("Installing essential packages only (no PyTorch/Transformers)...")
    print("This will use template-based bio generation instead of AI models.")
    print()
    
    success_count = 0
    for package in essential_packages:
        if install_package(package):
            success_count += 1
    
    print(f"\n📊 Installation Summary:")
    print(f"✅ Successfully installed: {success_count}/{len(essential_packages)} packages")
    
    if success_count >= 6:  # At least 6 out of 9 packages needed
        print("\n🎉 Installation completed successfully!")
        print("You can now run the application with: python run_simple.py")
        
        # Create directories
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('backend', exist_ok=True)
        print("📁 Created necessary directories")
        
        # Test critical imports
        print("\n🧪 Testing critical imports...")
        try:
            import flask
            print("✅ Flask - OK")
        except ImportError:
            print("❌ Flask - FAILED")
            
        try:
            import pandas
            print("✅ Pandas - OK")
        except ImportError:
            print("❌ Pandas - FAILED")
            
        try:
            import sklearn
            print("✅ Scikit-learn - OK")
        except ImportError:
            print("❌ Scikit-learn - FAILED")
        
    else:
        print(f"\n⚠️  Installation completed with {len(essential_packages) - success_count} failures")
        print("Critical packages may be missing. The app might not work properly.")
        print("Try running: pip install --upgrade pip")
        print("Then run this script again.")

if __name__ == "__main__":
    main()
