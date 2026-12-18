# Windows Dashboard

This folder packages the existing Flask dashboard as a Windows desktop executable. It imports the current application and does not change web application source code.

## Build

Run `build.bat` from Windows. It creates `dist\Dashboard.exe`.

Requirements:
- 64-bit Windows
- Python 3.10 or newer
- Internet access for the first package install
- Microsoft Edge WebView2 Runtime (normally included in current Windows)

Set the normal application environment variables in `.env` or system environment before launching. The executable is a desktop wrapper and still uses the existing MongoDB configuration.
