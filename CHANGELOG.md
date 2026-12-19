# Release notes

## 3.0.0 · Windows x64 preview

- Cut sections disappear from the timeline. The preview and export follow the same remaining footage.
- Undo and redo restore cuts, selections and speed edits.
- A muted 10 fps preview shows speed changes without running motion estimation.
- Export settings explain resolution, frame rate, smoothing and audio.
- A per-user Windows installer includes the editor and offers verified media tool downloads when needed.

### Verification

The desktop controls and FFmpeg pipeline were tested on Linux. The automated cut test removes a four second red section from a color test clip, then checks the remaining frames, duration and audio. The installer payload was extracted and compared with its build directory. Native installation and launch still require verification on Windows.
