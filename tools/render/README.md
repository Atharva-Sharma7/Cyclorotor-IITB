# Cloud render package: v21.1 quad-cyclocopter flight

This folder renders the **simulated** flight of the CycloDrone-M2 quad-cyclocopter (four v21.1 cyclorotor modules) as a path-traced video in Blender Cycles. Nothing is hand-animated:

- **Geometry** is the AutoCAD model itself. `cyclocopter_v21_1.lsp` built it, and AutoCAD STLOUT exported it at FACETRES 10, one STL per CAD block and material.
- **Motion** comes from the 6-DOF flight simulation (`tools/flight/`), resampled to 240 Hz in `track.csv`. The track holds the body pose, the rotor angle and turntable angle of every module, and the thrusts.
- **Blade pitch and rods** follow the four-bar in `kin211.py`. It matches AutoCAD's `c211:blade-state` to 5 × 10⁻⁷ mm over 10,080 values.

It is built by `python tools/render/prepare_render.py` in the project and needs nothing else from it.

## Requirements
- Blender 4.2 LTS or newer, from the official site, download.blender.org.
- ffmpeg.
- Python 3 with Pillow.
- A GPU is optional. The script picks OptiX, CUDA, HIP, oneAPI or Metal if present, and the CPU otherwise.

## Run
```bash
blender -b -P render_cyclocopter.py -- --preset draft --every 60
```
```bash
blender -b -P render_cyclocopter.py -- --preset max
```
```bash
python post_encode.py --preset max
```
The first command is a check that renders about 40 frames spread through the flight. The second renders the final video. The third adds the captions and writes the MP4 files.

Frames already on disk are skipped, so the same command resumes an interrupted job. For parallel jobs, use `--start` and `--end` to split the range. To tune the quality to the machine, use `--fps`, `--samples` and `--res`.

| Preset | Resolution | fps | Samples (adaptive, denoised) | Bit depth | DOF | Frames for 73.5 s |
|---|---|---|---|---|---|---|
| **max** | 3840 × 2160 | 60 | 1024, noise 0.005 | 16-bit | yes | 4411 |
| high | 2560 × 1440 | 30 | 384, noise 0.01 | 16-bit | yes | 2206 |
| fast | 1920 × 1080 | 30 | 128, noise 0.02 | 8-bit | yes | 2206 |
| draft | 960 × 540 | 30 | 16 | 8-bit | no | 2206 |

All presets use these settings:
- Cycles path tracing with the OpenImageDenoise denoiser.
- Motion blur at a 180° shutter, with 7 to 9 motion steps on the rotors, so the spinning blades blur along arcs, not chords.
- The AgX view transform.
- A Nishita physical sky with a sun.
- A concrete apron and landing pad, plus marker cones every 4 m for a sense of speed.
- Orange thrust arrows; `--no-arrows` turns them off.

## Output
- `out/frames_<preset>/f_#####.png`
- `out/cyclocopter_v21_1_flight_<preset>.mp4`: H.264 at CRF 14. A 4K render also gets a 1080p copy.

## What the video shows (timeline from `scene.json`)

| Time | Action | Camera |
|---|---|---|
| 0–9 s | spool-up, take-off, hover | tripod |
| 9–21 s | forward flight 24 m with the body level, thrust vectored by the turntables | tracking alongside |
| 21–32 s | hover, then sideways 8 m; this needs a roll, because the rotor axes are lateral | front |
| 32–36 s | yaw 90° in place by differential vectoring | orbit |
| 36–48 s | climb to 3.5 m, then hover in a 4 m/s side gust | wide |
| 48–62 s | return to the pad while yawing back | chase |
| 62–73.5 s | descent and landing | low tripod |
