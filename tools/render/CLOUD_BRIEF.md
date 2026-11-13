# Brief: render the v21.1 quad-cyclocopter flight in the cloud, at the best quality available

**Goal.** Turn this folder into a photoreal MP4 of the simulated flight on cloud hardware, never on the owner's PC. Use the `max` preset (4K UHD, 60 fps, 1024 samples) if the machine can finish it within the time budget. Otherwise use the closest setting that can. The data is final; change only `render_cyclocopter.py` if the Blender version needs it.

## 1. Set up
1. Install Blender 4.2 LTS or newer, Linux x64 tarball, from download.blender.org (official source only).
2. Install ffmpeg (apt) and Pillow (pip).
3. Run `nvidia-smi`, or the platform's equivalent, to record the GPU, if any.

## 2. Check the scene (draft)
```bash
blender -b -P render_cyclocopter.py -- --preset draft --every 60
```
Open about six of the frames and check each of these:
- The drone sits on the pad at frame 1 with its skids on the ground.
- All four rotors are present, and their blades blur when spinning.
- The camera keeps the drone in frame in every shot.
- Materials read correctly: dark carbon, brushed aluminium, red motors, blue servos.
- The sky and ground are lit, and no frame is black.

If Blender reports an API error, fix the script; the likely spots are the keyframe and action code and the sky node. Then rerun.

## 3. Time the final quality
```bash
blender -b -P render_cyclocopter.py -- --preset max --start 1200 --end 1202
```
1. Read the seconds per frame from the log.
2. Total time = 4411 frames × seconds per frame.
3. Time budget: 10 hours, unless the owner sets another. Choose the first option that fits:
   1. `--preset max`
   2. `--preset max --samples 512`
   3. `--preset max --fps 30` (2206 frames)
   4. `--preset high`
   5. `--preset fast`

   Keep 4K before 60 fps, and keep motion blur and denoising on in every case.

## 4. Render
Run the chosen command. Split long jobs with `--start`/`--end`; already-rendered frames are skipped, so a restart resumes. Then run:
```bash
python post_encode.py --preset max
```
Add `--fps 30` here if you rendered at 30 fps.

## 5. Acceptance
- The frame count equals the expected count, with no missing or black frames: check file sizes and mean brightness.
- The MP4 plays, and its duration is 73.5 s ± 0.1.
- The captions appear in the right phases: title, forward flight, sideways flight, yaw, gust, landing.
- Spot-check frames at 15 s, 30 s, 34 s, 44 s and 70 s.

## 6. Deliver
Commit these to a branch and report the branch name:
- the MP4 or MP4s (under 100 MB each; otherwise use the 1080p copy plus Git LFS);
- six stills, one from each shot;
- the render log.

Include the chosen settings and the seconds per frame in the report. Do not commit the frame folders.
