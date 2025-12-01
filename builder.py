import os
import subprocess
import sys

def build_nuitka():
    # ✅ Flask App Configuration
    source_file = "app.py"                    # Your main Flask file
    icon_file = "clock_icon.png"              # Your icon
    templates_dir = "templates"               # HTML templates folder
    
    # Check required files/folders
    if not os.path.exists(source_file):
        print(f"❌ ERROR: {source_file} not found!")
        return
    if not os.path.exists(icon_file):
        print(f"❌ ERROR: {icon_file} not found!")
        return
    if not os.path.exists(templates_dir):
        print(f"❌ ERROR: {templates_dir}/ folder not found!")
        return
    
    # Install imageio if missing (for PNG→ICO conversion)
    try:
        import imageio
        print("✅ imageio ready")
    except ImportError:
        print("📦 Installing imageio...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "imageio"])
    
    # ✅ COMPLETE Nuitka command for Flask + templates
    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",                    # Include all dependencies
        "--onefile",                      # Single EXE
        f"--windows-icon-from-ico={icon_file}",  # PNG icon
        "--windows-disable-console",       # No console window
        "--remove-output",                # Clean previous builds
        
        # ✅ FLASK-SPECIFIC INCLUDES
        "--include-package=flask",         # Flask framework
        "--include-package=jinja2",        # Template engine
        "--include-package=werkzeug",      # Flask dependency
        "--include-package=serial",        # PySerial for COM ports
        "--include-package=pyserial",      # Alternative serial name
        
        # ✅ TEMPLATES & STATIC FILES
        f"--include-data-dir={templates_dir}={templates_dir}/",  # HTML templates
        "--include-data-dir=static=static/",  # CSS/JS if you have static folder
        
        source_file
    ]
    
    print("🚀 Building Meter RTC Sync Tool (Flask)...")
    print(f"📁 Source: {source_file}")
    print(f"📁 Templates: {templates_dir}/")
    print(f"🖼️  Icon: {icon_file}")
    print("Command:", " ".join(cmd))
    print("-" * 70)
    
    # Execute build
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("\n✅ BUILD SUCCESS!")
        print("📁 EXE Location: app.dist/app.exe")
        print("🎉 Ready for distribution - 100% offline!")
        print("\nTest: Double-click app.exe → Flask starts + browser opens")
    else:
        print("\n❌ BUILD FAILED:")
        print("STDOUT:\n", result.stdout)
        print("STDERR:\n", result.stderr)

if __name__ == "__main__":
    build_nuitka()
