#!/usr/bin/env python3
"""One image: rain starts the exact second the laundry goes out.
Pure-stdlib rasterizer (no PIL in the grader): smug sun, one dark cloud
parked precisely over a fresh laundry line, first fat drops, owner realizing.
"""
import os, math, random, zlib, struct

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c):
    x = int(x); y = int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if len(c) == 4:
            a = c[3] / 255.0
            buf[i] = int(buf[i] * (1 - a) + c[0] * a)
            buf[i+1] = int(buf[i+1] * (1 - a) + c[1] * a)
            buf[i+2] = int(buf[i+2] * (1 - a) + c[2] * a)
        else:
            buf[i], buf[i+1], buf[i+2] = c[0], c[1], c[2]

class Draw:
    def line(self, pts, fill, width=1):
        (x1, y1), (x2, y2) = pts[0], pts[1]
        steps = int(max(abs(x2-x1), abs(y2-y1))) + 1
        r = width / 2
        for s in range(steps + 1):
            cx = x1 + (x2-x1) * s / steps; cy = y1 + (y2-y1) * s / steps
            for yy in range(int(cy-r), int(cy+r)+1):
                for xx in range(int(cx-r), int(cx+r)+1):
                    if (xx-cx)**2 + (yy-cy)**2 <= r*r + 1:
                        px(xx, yy, fill)
    def rectangle(self, box, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = [int(v) for v in box]
        if fill:
            for yy in range(y1, y2+1):
                for xx in range(x1, x2+1):
                    px(xx, yy, fill)
        if outline:
            for w in range(width):
                self.line([(x1, y1+w), (x2, y1+w)], outline)
                self.line([(x1, y2-w), (x2, y2-w)], outline)
                self.line([(x1+w, y1), (x1+w, y2)], outline)
                self.line([(x2-w, y1), (x2-w, y2)], outline)
    def rounded_rectangle(self, box, radius, fill=None):
        x1, y1, x2, y2 = box; r = radius
        for yy in range(int(y1), int(y2)+1):
            for xx in range(int(x1), int(x2)+1):
                cx = min(max(xx, x1+r), x2-r); cy = min(max(yy, y1+r), y2-r)
                if (xx-cx)**2 + (yy-cy)**2 <= r*r or (x1+r <= xx <= x2-r) or (y1+r <= yy <= y2-r):
                    if fill: px(xx, yy, fill)
    def ellipse(self, box, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = box
        cx, cy = (x1+x2)/2, (y1+y2)/2; rx, ry = (x2-x1)/2, (y2-y1)/2
        for yy in range(int(y1), int(y2)+1):
            for xx in range(int(x1), int(x2)+1):
                v = ((xx-cx)/max(rx,1))**2 + ((yy-cy)/max(ry,1))**2
                if v <= 1:
                    if outline and v > (1 - width/max(rx,ry))**2:
                        px(xx, yy, outline)
                    elif fill:
                        px(xx, yy, fill)
    def polygon(self, pts, fill=None, outline=None):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys))+1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy-y1) * (x2-x1) / (y2-y1))
            nodes.sort()
            for i in range(0, len(nodes)-1, 2):
                for xx in range(int(nodes[i]), int(nodes[i+1])+1):
                    if fill: px(xx, yy, fill)
        if outline:
            for i in range(len(pts)):
                self.line([pts[i], pts[(i+1) % len(pts)]], outline, width=2)
    def arc(self, box, start, end, fill, width=1):
        x1, y1, x2, y2 = box
        cx, cy = (x1+x2)/2, (y1+y2)/2; rx, ry = (x2-x1)/2, (y2-y1)/2
        a = start
        while a <= end:
            xx = cx + rx * math.cos(math.radians(a)); yy = cy + ry * math.sin(math.radians(a))
            self.line([(xx, yy), (xx, yy)], fill, width=width)
            a += 0.5

d = Draw()
random.seed(7)
# sky gradient: sunny left -> grey right
for x in range(W):
    t = x / W
    r = int(110 + 40 * t); g = int(195 - 45 * t); b = int(250 - 60 * t)
    d.line([(x, 0), (x, 760)], fill=(r, g, b))

# smug sun top-left, sunglasses, watching
sx, sy, sr = 150, 150, 95
for a in range(0, 360, 30):
    x1 = sx + math.cos(math.radians(a)) * (sr + 12); y1 = sy + math.sin(math.radians(a)) * (sr + 12)
    x2 = sx + math.cos(math.radians(a)) * (sr + 55); y2 = sy + math.sin(math.radians(a)) * (sr + 55)
    d.line([(x1, y1), (x2, y2)], fill=(255, 190, 0), width=16)
d.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], fill=(255, 215, 40), outline=(240, 160, 0), width=6)
d.rounded_rectangle([sx-72, sy-38, sx-8, sy+2], 12, fill=(30, 30, 40))
d.rounded_rectangle([sx+8, sy-38, sx+72, sy+2], 12, fill=(30, 30, 40))
d.line([(sx-8, sy-22), (sx+8, sy-22)], fill=(30, 30, 40), width=8)
d.arc([sx-45, sy+5, sx+55, sy+75], 15, 130, fill=(160, 90, 0), width=9)  # smirk

# ground
d.rectangle([0, 760, W, H], fill=(86, 170, 80))
d.rectangle([0, 760, W, 790], fill=(105, 195, 95))
for _ in range(90):
    x = random.randint(0, W); y = random.randint(800, 1010)
    d.line([(x, y), (x+random.randint(-6, 6), y-18)], fill=(60, 140, 60), width=4)

# THE cloud: dark, parked exactly over the laundry, with a guilty face
cx, cy = 590, 215
for (ox, oy, r) in [(-210, 30, 120), (-110, -45, 145), (20, -70, 165), (150, -40, 140), (240, 35, 110), (0, 45, 150)]:
    d.ellipse([cx+ox-r, cy+oy-r, cx+ox+r, cy+oy+r], fill=(72, 82, 105))
d.rounded_rectangle([cx-320, cy-10, cx+340, cy+105], 55, fill=(72, 82, 105))
# cloud eyes looking down at laundry, sly
for ex in (cx-70, cx+70):
    d.ellipse([ex-34, cy-55, ex+34, cy+13], fill=(255, 255, 255))
    d.ellipse([ex-13, cy-18, ex+13, cy+8], fill=(25, 25, 35))  # pupils down
d.arc([cx-55, cy+18, cx+55, cy+95], 20, 160, fill=(30, 35, 50), width=10)  # grin

# laundry line
ly = 430
d.line([(70, ly), (960, ly-25)], fill=(60, 45, 35), width=7)
d.rectangle([55, ly-10, 82, 790], fill=(120, 85, 55))
d.rectangle([945, ly-35, 972, 790], fill=(120, 85, 55))

def pin(x, y):
    d.rectangle([x-7, y-22, x+7, y+16], fill=(245, 180, 40), outline=(180, 120, 0), width=2)

def shirt(x, y, w, h, color):
    d.polygon([(x, y), (x+w, y), (x+w+38, y+55), (x+w-5, y+95), (x+w-5, y+h),
               (x+5, y+h), (x+5, y+95), (x-38, y+55)], fill=color, outline=(0, 0, 0, 90))
    d.arc([x+w//2-32, y-18, x+w//2+32, y+38], 0, 180, fill=(255, 255, 255, 0), width=5)
    pin(x+18, y); pin(x+w-18, y)

def sheet(x, y, w, h, color, stripe):
    d.rectangle([x, y, x+w, y+h], fill=color, outline=(0, 0, 0, 80), width=3)
    for i in range(1, 4):
        d.line([(x, y+h*i//4), (x+w, y+h*i//4)], fill=stripe, width=10)
    pin(x+20, y); pin(x+w-20, y)

shirt(120, ly+5, 150, 210, (255, 90, 90))
sheet(320, ly, 200, 250, (255, 255, 255), (120, 190, 255))
shirt(565, ly-8, 150, 210, (255, 205, 40))
# trousers
tx, ty = 770, ly-15
d.polygon([(tx, ty), (tx+130, ty), (tx+120, ty+240), (tx+78, ty+240), (tx+65, ty+90),
           (tx+52, ty+240), (tx+10, ty+240)], fill=(70, 110, 220), outline=(0, 0, 0, 90))
pin(tx+20, ty); pin(tx+110, ty)

# FIRST FAT RAINDROPS: only over the laundry, huge, with splash crowns
def drop(x, y, s=1.0):
    w, h = 34*s, 58*s
    d.polygon([(x, y-h), (x-w/2, y+h*0.25), (x+w/2, y+h*0.25)], fill=(40, 130, 255))
    d.ellipse([x-w/2, y-h*0.15, x+w/2, y+h*0.55], fill=(40, 130, 255))
    d.ellipse([x-w*0.28, y, x-w*0.05, y+h*0.3], fill=(190, 225, 255))

for (x, y, s) in [(190, 360, 1.1), (300, 330, 0.9), (420, 375, 1.25), (520, 320, 1.0),
                  (640, 365, 1.2), (740, 325, 0.9), (845, 360, 1.15), (250, 300, 0.75),
                  (580, 295, 0.8), (900, 315, 0.8)]:
    # motion streak above each drop so the fall reads at thumbnail size
    d.line([(x - 14, y - 95 * s), (x, y - 58 * s)], fill=(70, 160, 255, 220), width=9)
    drop(x, y, s)
# splashes ON the fresh laundry (wet spots)
for (x, y) in [(195, 500), (420, 520), (640, 500), (835, 515), (470, 610), (170, 590)]:
    d.ellipse([x-42, y-20, x+42, y+20], fill=(90, 160, 235, 200))
    for a in range(-160, -15, 28):
        x2 = x + math.cos(math.radians(a)) * 58; y2 = y + math.sin(math.radians(a)) * 42
        d.line([(x, y), (x2, y2)], fill=(40, 130, 255), width=7)
        d.ellipse([x2-8, y2-8, x2+8, y2+8], fill=(40, 130, 255))

# OWNER bottom-left foreground: huge realizing face, empty basket, last sock in hand
ox, oy = 235, 800
# body / shirt
d.rounded_rectangle([ox-105, oy+95, ox+115, H+20], 45, fill=(255, 140, 0))
# head
d.ellipse([ox-105, oy-115, ox+105, oy+115], fill=(255, 205, 160), outline=(200, 150, 105), width=5)
# hair tuft
for i in range(5):
    d.arc([ox-80+i*32, oy-150, ox-10+i*32, oy-70], 180, 340, fill=(70, 45, 25), width=13)
# eyes wide, looking UP at cloud
for ex in (ox-48, ox+48):
    d.ellipse([ex-30, oy-55, ex+30, oy+18], fill=(255, 255, 255), outline=(120, 90, 60), width=3)
    d.ellipse([ex-11, oy-52, ex+11, oy-28], fill=(25, 25, 35))
    d.line([(ex-32, oy-72), (ex+30, oy-88)], fill=(70, 45, 25), width=10)  # raised brows
# O mouth
d.ellipse([ox-30, oy+38, ox+30, oy+98], fill=(120, 45, 40), outline=(90, 30, 25), width=4)
# one fat drop landing on forehead
drop(ox+78, oy-118, 0.85)
# arm up holding last sock, frozen mid-hang
d.line([(ox+95, oy+130), (ox+215, oy+5)], fill=(255, 205, 160), width=42)
d.ellipse([ox+192, oy-22, ox+240, oy+26], fill=(255, 205, 160))
# sock in hand
d.polygon([(ox+205, oy-15), (ox+248, oy-15), (ox+248, oy+55), (ox+285, oy+85),
           (ox+275, oy+125), (ox+205, oy+115)], fill=(240, 90, 170), outline=(0, 0, 0, 80))
d.rectangle([ox+205, oy-15, ox+248, oy+8], fill=(255, 255, 255))
# empty laundry basket at feet
bx, by = 520, 905
d.polygon([(bx-110, by), (bx+150, by), (bx+120, by+105), (bx-80, by+105)], fill=(170, 120, 70), outline=(120, 80, 40))
d.rectangle([bx-122, by-22, bx+162, by+8], fill=(195, 145, 85), outline=(120, 80, 40), width=3)
for i in range(6):
    d.line([(bx-85+i*42, by+12), (bx-68+i*38, by+98)], fill=(120, 80, 40), width=6)


def save_png(path):
    raw=b''.join(b'\x00'+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag,data):
        c=struct.pack('>I',len(data))+tag+data
        return c+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,9))
    png+=chunk(b'IEND',b'')
    with open(path,'wb') as f: f.write(png)
    os.chmod(path,0o644)

out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
save_png(out)
print("wrote", out, os.path.getsize(out), "bytes")
