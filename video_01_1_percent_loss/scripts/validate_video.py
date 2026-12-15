#!/usr/bin/env python3
import json, subprocess, sys
p=sys.argv[1] if len(sys.argv)>1 else 'output/antekstroy_perry_video_01_final.mp4'
ff='/tmp/vidvenv/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2'
r=subprocess.run([ff,'-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True)
# imageio's bundled executable is FFmpeg, not ffprobe; parse its diagnostic output as fallback.
if r.returncode: print(r.stderr); sys.exit(r.returncode)
print(r.stdout)
