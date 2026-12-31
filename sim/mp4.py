"""Join the rendered frames into an MP4.  blender -b --factory-startup --python mp4.py -- FRAME_DIR OUT.mp4 [repeats]"""
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
frame_dir, out = Path(args[0]).resolve(), str(Path(args[1]).resolve())
repeats = int(args[2]) if len(args) > 2 else 1
files = sorted(f.name for f in frame_dir.glob("f*.png")) * repeats

scene = bpy.context.scene
editor = scene.sequence_editor_create()
strip = editor.sequences.new_image("frames", str(frame_dir / files[0]), channel=1, frame_start=1)
for name in files[1:]:
    strip.elements.append(name)
strip.frame_final_duration = len(files)

r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
r.fps = 20
scene.frame_start, scene.frame_end = 1, len(files)
scene.view_settings.view_transform = "Standard"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"
r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = "HIGH"
r.ffmpeg.gopsize = 20
r.filepath = out
bpy.ops.render.render(animation=True)
print("frames written:", len(files))
