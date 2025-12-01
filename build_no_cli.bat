nuitka --onefile ^
    --windows-console-mode=disable ^
    --windows-icon-from-ico=clock_icon.ico ^
    --include-data-dir=templates=templates ^
    --include-package=flask ^
    --include-package=jinja2 ^
    --include-package=werkzeug ^
    --include-package=webview ^
    --include-package=pywebview ^
    --include-package=serial ^
    --exclude-module=webview.platforms.android ^
    --exclude-module=webview.platforms.edgechromium ^
    --exclude-module=webview.platforms.cocoa ^
    app.py
