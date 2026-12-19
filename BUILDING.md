# Building Tempo

## Run the editor

Use Python 3.12 with Tk and recent FFmpeg and FFprobe builds on PATH. The encoder needs libx264, AAC, atempo and minterpolate. On Windows, the editor can also download the pinned tools on request. Run these commands from the checkout.

```shell
python -m unittest -v test_tempo
python tempo.py
```

The integration test creates synthetic footage, deletes the middle color and retimes a selection across the join. It checks all output frames, the audio track and the final duration.

## Package Windows x64

Use a clean Debian 13 x64 environment with NSIS 3.11 and its amd64 stubs. In a container running as root, install the build tools and run the packaging script.

```shell
apt-get update
apt-get install -y ca-certificates python3 msitools nsis
python3 build_release.py
```

The script verifies the CPython embedded distribution and Tcl/Tk MSI by SHA-256, stages them in a temporary directory, builds the launcher and installer, and writes the unsigned EXE and its checksum to `dist/`. An incorrect download stops the build. A locally rebuilt installer may differ in timestamps from a published release.

## Release checks

1. Review changes to the source, installer, pinned downloads and workflows. Run the tests.
2. On Windows x64, install as a standard user. Test launch with and without local media tools, cancellation, a trim and a speed curve. Verify uninstallation leaves user videos intact.
3. If signing has been configured, verify the signed output with Windows Authenticode and regenerate the checksum for the final file.
4. Upload only the release installer and matching checksum. State the signing status and link the [Code signing policy](SIGNING.md).
