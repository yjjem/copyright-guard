# Building copyright-guard (macOS and Windows)

Same spec for both platforms. The OS you run PyInstaller on determines the output:

| Build on   | Output (folder with exe + packages) |
|------------|--------------------------------------|
| **macOS**  | `dist/copyright-guard/` → run `dist/copyright-guard/copyright-guard` |
| **Windows**| `dist/copyright-guard/` → run `dist/copyright-guard/copyright-guard.exe` |

## Prerequisites

- Python 3.12+, deps installed (`uv sync` or `pip install -e ".[build]"`)
- PyInstaller: `uv pip install pyinstaller` or `pip install pyinstaller`

## Build (current OS)

```bash
pyinstaller copyright_guard.spec
```

## Build both macOS and Windows

Run the same command on each OS (or use CI with a Mac and a Windows job). You cannot cross-compile.

## macOS: Fix com.apple.installer.pagecontroller error -1

That error usually means macOS is blocking or mis-handling the built binary. Do these **in order** after building:

**Step 1 – Remove quarantine** (run from project root):

```bash
xattr -cr dist/copyright-guard
```

**Step 2 – Ad-hoc sign the binary**:

```bash
codesign --force --deep --sign - dist/copyright-guard
```

**Step 3 – Open it**

- **Option A:** In Terminal: `./dist/copyright-guard` (confirms it runs).
- **Option B:** In Finder: **Right-click** `dist/copyright-guard` → **Open** → confirm with **Open**. After that, double-click is enough.

If you still see the error:

- Run from Terminal to see the real error: `./dist/copyright-guard`
- Ensure `entitlements-mac.plist` exists in the project root when you run `pyinstaller copyright_guard.spec`
- For distribution: sign with your Developer ID and notarize with Apple

## Optional: macOS universal binary

```bash
pyinstaller copyright_guard.spec --target-arch=universal2
```

## After building

- Config files (`.ini`, `client_secret.json`) are read/written next to the executable. The runtime hook copies bundled defaults on first run if missing.
- **Chrome/Chromium** must be installed on the target machine for whois/address search (Selenium).
