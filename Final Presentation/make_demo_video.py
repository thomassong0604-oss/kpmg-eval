"""Terminal-style video of demo_grade_one.py; the output lines come from running the real script."""
import subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
REPO = "/home/claude/kpmg-eval"
out = subprocess.run([sys.executable, f"{REPO}/Final Presentation/demo_grade_one.py"], capture_output=True, text=True, check=True).stdout.strip().split("\n")
W, H, FPS = 1920, 1080, 30
mono = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
bold = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
BG, FG, DIM, GREEN, PINK, NAVY = "#1F2430", "#F2F4F8", "#9AA3B2", "#7CE0A3", "#FF9DBB", "#2F3A8F"
CMD = 'python3 "Final Presentation/demo_grade_one.py"'
q = textwrap.wrap(out[0], 78, subsequent_indent=" " * 10)
blocks = [(q, FG, None), ([out[1]], FG, "Gold answer, computed from SEC XBRL data"),
          ([out[2]], PINK, "The agent's answer is graded: wrong_period"), ([out[3]], GREEN, "A correct answer passes")]

def frame(typed, shown, caption, cursor=True):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=NAVY)
    d.text((70, 30), "Evaluation & Testing · live grader demo", font=bold(44), fill="white")
    y = 190
    d.text((70, y), "$ " + CMD[:typed] + ("▌" if cursor and shown == 0 else ""), font=mono(34), fill=FG); y += 90
    for lines, col, _ in blocks[:shown]:
        for ln in lines:
            d.text((70, y), ln, font=mono(34), fill=col); y += 52
        y += 34
    if caption:
        d.rounded_rectangle([70, 900, W - 70, 1010], 18, fill="#2B3242")
        d.text((110, 928), caption, font=bold(40), fill="white")
    return im

if len(sys.argv) > 1:   # preview the fullest frame
    frame(len(CMD), 4, blocks[3][2]).save("preview.png"); sys.exit()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "tmp_demo.mp4"], stdin=subprocess.PIPE)
def hold(im, sec):
    b = im.tobytes()
    for _ in range(round(sec * FPS)): ff.stdin.write(b)
hold(frame(0, 0, "One command runs our real grader on one gold question"), 2.0)
for i in range(1, len(CMD) + 1): hold(frame(i, 0, "One command runs our real grader on one gold question"), 2 / FPS)
hold(frame(len(CMD), 0, None), 0.6)
hold(frame(len(CMD), 1, "The question, from the gold set"), 3.0)
for n in (2, 3, 4): hold(frame(len(CMD), n, blocks[n - 1][2]), 3.5 if n > 2 else 2.5)
hold(frame(len(CMD), 4, "The label tells the owning team exactly what to fix"), 3.5)
ff.stdin.close(); sys.exit(ff.wait())
