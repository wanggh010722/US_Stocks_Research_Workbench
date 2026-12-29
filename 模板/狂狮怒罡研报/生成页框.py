"""Draw the reusable page decoration from explicit geometry, not report content."""
from pathlib import Path
from PIL import Image, ImageDraw

here = Path(__file__).resolve().parent
dpi = 300
def px(cm):
    return round(cm * dpi / 2.54)

canvas = Image.new("RGBA", (px(21), px(29.7)), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)
def box(bounds, color):
    draw.rectangle(tuple(px(value) for value in bounds), fill=color)

# A warm, narrow surround leaves the entire reading area white.
paper = "#F1EEE6"
black = "#171717"
gold = "#8F763D"
box((0, 0, 21, 1.05), paper)
box((0, 28.65, 21, 29.7), paper)
box((0, 0, 1.05, 29.7), paper)
box((19.95, 0, 21, 29.7), paper)
box((0, 0, 21, 0.28), black)
box((0, 0.28, 21, 0.34), gold)
box((0, 29.36, 21, 29.42), gold)
box((0, 29.42, 21, 29.7), black)
box((0.25, 0.34, 0.29, 29.36), black)
box((20.71, 0.34, 20.75, 29.36), black)
draw.rectangle((px(.82), px(.75), px(20.18), px(28.95)), outline=gold, width=px(.018))
# Short, heavier corner details make the frame deliberate at small screen size.
for x, y, sx, sy in ((.82,.75,1,1),(20.18,.75,-1,1),(.82,28.95,1,-1),(20.18,28.95,-1,-1)):
    draw.line([(px(x),px(y+sy*.60)),(px(x),px(y)),(px(x+sx*.60),px(y))],fill=gold,width=px(.055))
output = here / "资源" / "黑金页框.png"
output.parent.mkdir(parents=True, exist_ok=True)
canvas.save(output, dpi=(dpi,dpi))
print(output)
