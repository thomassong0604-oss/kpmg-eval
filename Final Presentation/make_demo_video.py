"""Render demo_grader_tour.py as a terminal-style video (three scenes). Every line shown comes from running that script's parts().

    python3 make_demo_video.py OUTDIR [preview]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demo_grader_tour import parts  # noqa: E402

OUT = Path(sys.argv[1])
W, H, FPS = 1920, 1080, 30
mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 30)
head, cap = (ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s) for s in (44, 40))
BG, FG, NAVY = "#1F2430", "#F2F4F8", "#2F3A8F"
COL = {"good": "#7CE0A3", "bad": "#FF9DBB", None: FG}
CMD = 'python3 "Final Presentation/demo_grader_tour.py"'


def frame(title, lines, shown, caption, typed=len(CMD)):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=NAVY)
    d.text((70, 30), "Evaluation & Testing · grader demo", font=head, fill="white")
    d.text((W - 70, 34), title, font=cap, fill="#DCE1F7", anchor="ra")
    d.text((70, 160), "$ " + CMD[:typed] + ("▌" if typed < len(CMD) else ""), font=mono, fill="#9AA3B2")
    for i, (t, tag) in enumerate(lines[:shown]):
        d.text((70, 250 + i * 56), t, font=mono, fill=COL[tag])
    if caption:
        d.rounded_rectangle([70, 910, W - 70, 1020], 18, fill="#2B3242")
        d.text((110, 938), caption, font=cap, fill="white")
    return im


scenes = parts()
if len(sys.argv) > 2:   # full-size stills of the fullest moment of each scene
    for i, (title, caption, lines) in enumerate(scenes):
        frame(title, lines, len(lines), caption).save(OUT / f"preview{i + 1}.png")
    sys.exit()

files = []
for i, (title, caption, lines) in enumerate(scenes):
    tmp, final = OUT / f"tmp_scene{i}.mp4", OUT / f"scene{i}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)

    def hold(im, sec):
        b = im.tobytes()
        for _ in range(round(sec * FPS)):
            ff.stdin.write(b)

    if i == 0:   # type the command once, in the first scene
        for n in range(0, len(CMD) + 1, 2):
            hold(frame(title, lines, 0, None, n), 2 / FPS)
    hold(frame(title, lines, 0, None), 0.5)
    for n in range(1, len(lines) + 1):
        if lines[n - 1][0]:
            hold(frame(title, lines, n, None), 1.5 if i == 0 and n > 2 else 0.9)
    hold(frame(title, lines, len(lines), caption), 4.0)
    ff.stdin.close()
    assert ff.wait() == 0
    tmp.rename(final)
    files.append(final)
(OUT / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"), "-c", "copy", str(OUT / "Eval_Grader_Demo.mp4")], check=True)
