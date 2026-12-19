# Tempo

**Smooth slow motion for low-end Windows PCs.**

Tempo is a lightweight local video editor designed for older processors, modest graphics hardware and limited RAM. Its reduced-resolution preview keeps editing practical, while CPU-based motion estimation generates intermediate frames during export. A dedicated GPU is optional.

## Download

| Download | Description |
| --- | --- |
| **[Windows installer (EXE)](https://github.com/shibil62/Tempo/releases/latest/download/Tempo-3-Setup.exe)** | Windows x64 setup |
| [Windows installer (MSI)](https://github.com/shibil62/Tempo/releases/latest/download/Tempo-3-Setup.msi) | Same app as an MSI package |
| [Source code (ZIP)](https://github.com/shibil62/Tempo/archive/refs/heads/main.zip) | Latest source |
| [All releases and checksums](https://github.com/shibil62/Tempo/releases/latest) | Release notes and SHA-256 |

The installer is unsigned while SignPath project approval is pending. Download it directly using the links above, or open the Releases section.

## Features

- Motion-compensated slow motion with up to 60 FPS exports.
- Select the interval to retime from 0.125× to 8× and shape a custom five-point speed curve.
- Lightweight 448 × 252, 10 FPS preview with interpolation reserved for export.
- Precise video cutting, automatic gap closure, undo and redo.
- Local processing. No account or cloud video upload required.

[Windows releases](https://github.com/shibil62/Tempo/releases) · [Build instructions](BUILDING.md) · [Release notes](CHANGELOG.md) · [Code signing policy](SIGNING.md) · [MIT license](LICENSE)

## Install on Windows x64

Download `Tempo-3-Setup.exe`, or the MSI `Tempo-3-Setup.msi`, from the release assets. Use one of them, not both. The installer includes Python and Tcl/Tk. Tempo uses your existing FFmpeg and FFprobe if available. If either is missing, first launch offers a verified download of up to 60 MB. You can also install the tools yourself and reopen Tempo. It installs for the current user and adds shortcuts to the desktop and Start menu.

Uninstall through **Settings → Apps → Tempo**. Your videos and saved exports remain in place.

The current installer is **unsigned**. Check its SHA-256 against the checksum in the release. A matching checksum confirms that the file matches the published build. It does not verify the publisher.

```powershell
Get-FileHash .\Tempo-3-Setup.exe -Algorithm SHA256
Get-FileHash .\Tempo-3-Setup.msi -Algorithm SHA256
```

## Make a slow motion edit

For an eight second clip, try slowing only the middle four seconds.

1. Choose **Open video**. Make any cuts first.
2. Set **Start** to `2` and **End** to `6` in seconds. You can also drag the timeline handles.
3. Choose **0.5×**. The middle section now plays for eight seconds, giving a twelve second export. For a gradual transition, choose **Dip** and drag the five points on the curve.
4. Press **Space** to check the timing. Under **Settings**, choose **720p**, **60 fps** and **Smooth motion**.
5. Choose **Export MP4** and save to a new filename.

Tempo applies one speed curve to the highlighted range. Moving the range moves the effect. The rest plays at normal speed. The slider sets a constant rate from 0.125× to 8×.

## Cut and navigate

| Action | Result |
| --- | --- |
| Delete range or Delete | Remove the highlighted interval and close the gap |
| Trim to range | Keep only the highlighted interval |
| Start here / End here | Set a boundary at the playhead |
| Left / Right | Move by 0.05 seconds |
| Ctrl+Z / Ctrl+Y | Undo or redo an edit |
| Space | Play or pause the preview |

Times refer to the remaining timeline after each cut. Deleting the selected range clears its speed effect. Undo restores the previous edit. History is held in memory for up to 100 edits and clears when you open another clip or quit.

## Preview and export

| Setting | When to use it |
| --- | --- |
| 448 × 252, 10 fps preview | Check cuts and timing with less CPU work. Preview is silent. |
| 480p, 30 fps, smoothing off | Make a quick draft |
| 720p, 60 fps, smoothing on | Start here for slow motion on an older laptop |
| 1080p or original size | Keep more detail when render time permits |
| Include audio | Retime the first audio track and encode it as stereo AAC |

The output is an SDR H.264 MP4. Size presets cap the short edge without enlarging smaller footage. Smooth motion estimates movement between frames during export. It can take longer than the clip itself. Separate cuts render independently.

## Troubleshooting

- **Motion looks distorted.** Fast subjects, overlapping objects and abrupt scene changes can confuse interpolation. Try a gentler speed change or disable Smooth motion. Footage recorded at 60 or 120 fps gives the editor more frames to work with.
- **Colors look washed out.** Convert HDR clips to SDR before editing. Tempo does not tone map HDR.
- **Export stops.** Check write access and free space beside the destination. Tempo stores temporary segments there until the export finishes or is cancelled.
- **Audio sounds uneven.** Speed curves adjust audio in short steps. Use a constant speed or export without audio for extreme changes.

Fragments shorter than 50 ms are discarded. Cuts are subject to frame timing. Tempo does not save project files.

## Development

Run `python tempo.py` with Python 3.12, Tk, FFmpeg and FFprobe installed. See [BUILDING.md](BUILDING.md) for the packaging process and [NOTICE.txt](NOTICE.txt) for third party components. Report bugs with the input format, selected times, export settings and error message. Remove personal file paths before posting logs.

## Code signing policy

The Windows release is unsigned. See the [signing policy](SIGNING.md) for release ownership, the proposed SignPath process and verification requirements. Read the [privacy policy](PRIVACY.md) for details about optional downloads.

## License

Tempo is available under the [MIT License](LICENSE). Third party software retains its own license.
