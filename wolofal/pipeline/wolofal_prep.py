#!/usr/bin/env python3
"""
wolofal_prep.py — prepare a scanned/photographed Wolofal (Ajami) page for reading.

Pipeline (each step can be inspected with --debug):
  1. load            read image (EXIF-aware), optional manual 4-corner perspective fix
  2. deskew          estimate text-line angle (projection-profile) and rotate
  3. flatten light   divide by a large-scale background estimate (removes shadows / uneven light)
  4. denoise         non-local-means on the flattened gray image
  5. contrast        CLAHE, then black/white-point stretch
  6. binarize        Sauvola adaptive threshold (ink mask used for line detection + a B/W export)
  7. segment lines   row-profile peaks -> valleys, line pitch from autocorrelation
  8. crop + upscale  per-line crops (padding keeps the vowel marks above/below),
                     Lanczos upscale to a target letter size + mild unsharp
  9. report          pitch in source pixels, sharpness per line, and a WARNING when the source
                     is too small/blurry for the tiny vowel marks (rescan instead of upscaling).

Upscaling never invents detail: if the report says the source is below the minimum pitch,
the only real fix is a better scan/photo (see README.md).

Usage:
  python wolofal_prep.py page.jpg -o out/
  python wolofal_prep.py page.jpg -o out/ --halves --target-pitch 300
  python wolofal_prep.py page.jpg -o out/ --corners "x1,y1,x2,y2,x3,y3,x4,y4"   # TL,TR,BR,BL
"""
import argparse, json, pathlib, sys
import numpy as np
import cv2
from PIL import Image, ImageOps
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from skimage.filters import threshold_sauvola

MIN_PITCH_PX = 70     # below this (source px per text line) vowel marks are unreliable


# ---------- 1. load ----------
def load(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def warp_corners(img, corners):
    p = np.array(corners, np.float32).reshape(4, 2)           # TL, TR, BR, BL
    w = int(max(np.linalg.norm(p[0] - p[1]), np.linalg.norm(p[3] - p[2])))
    h = int(max(np.linalg.norm(p[0] - p[3]), np.linalg.norm(p[1] - p[2])))
    dst = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(p, dst), (w, h),
                               flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# ---------- 3/4/5 tone ----------
def flatten(gray):
    k = max(31, (min(gray.shape) // 8) | 1)
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    bg = cv2.GaussianBlur(bg, (0, 0), k / 3)
    flat = cv2.divide(gray, bg, scale=255)
    return flat


def stretch(gray, lo=1, hi=99):
    a, b = np.percentile(gray, [lo, hi])
    return np.clip((gray.astype(np.float32) - a) * 255.0 / max(b - a, 1), 0, 255).astype(np.uint8)


def clean_gray(img_bgr):
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    flat = flatten(gray)
    den = cv2.fastNlMeansDenoising(flat, None, h=6, templateWindowSize=5, searchWindowSize=15)
    cl = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(den)
    return stretch(cl)


def binarize(gray):
    win = max(25, (min(gray.shape) // 30) | 1)
    t = threshold_sauvola(gray, window_size=win, k=0.2)
    return (gray < t).astype(np.uint8) * 255          # ink = 255


# ---------- 2. deskew ----------
def estimate_skew(ink, span=6.0, step=0.25):
    small = cv2.resize(ink, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    h, w = small.shape
    best, best_a = -1, 0.0
    for a in np.arange(-span, span + step, step):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1.0)
        r = cv2.warpAffine(small, M, (w, h), flags=cv2.INTER_LINEAR)
        s = np.var(r.sum(axis=1, dtype=np.float64))
        if s > best:
            best, best_a = s, a
    return best_a


def rotate(img, angle, border):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE if border else cv2.BORDER_CONSTANT)


# ---------- 7. line segmentation ----------
def line_pitch(profile):
    p = profile - profile.mean()
    ac = np.correlate(p, p, mode="full")[len(p) - 1:]
    ac /= ac[0] + 1e-9
    lo = 25
    peaks, _ = find_peaks(ac[lo:len(p) // 2], prominence=0.05)
    return int(peaks[0] + lo) if len(peaks) else None


def segment_lines(ink):
    prof = ink.sum(axis=1).astype(np.float64) / 255.0
    pitch = line_pitch(gaussian_filter1d(prof, 2)) or max(40, ink.shape[0] // 20)
    sm = gaussian_filter1d(prof, pitch / 7)
    peaks, _ = find_peaks(sm, distance=int(pitch * 0.65), height=sm.max() * 0.06)
    if len(peaks) < 2:
        return pitch, [(0, ink.shape[0])]
    cuts = [0]
    for a, b in zip(peaks[:-1], peaks[1:]):
        cuts.append(a + int(np.argmin(sm[a:b + 1])))
    cuts.append(ink.shape[0])
    return pitch, [(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]


# ---------- 8. crop + upscale ----------
def unsharp(img, amount=0.6, sigma=1.2):
    blur = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + amount, blur, -amount, 0)


def upscale(img, scale):
    if abs(scale - 1) < 0.05:
        return img
    interp = cv2.INTER_LANCZOS4 if scale > 1 else cv2.INTER_AREA
    return unsharp(cv2.resize(img, None, fx=scale, fy=scale, interpolation=interp))


def sharpness(gray):
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("-o", "--out", default="out")
    ap.add_argument("--corners", help="x1,y1,x2,y2,x3,y3,x4,y4 = TL,TR,BR,BL of the page (perspective fix)")
    ap.add_argument("--no-deskew", action="store_true")
    ap.add_argument("--target-pitch", type=int, default=260, help="output px per text line (default 260)")
    ap.add_argument("--halves", action="store_true", help="also export right/left half of each line (RTL order)")
    ap.add_argument("--pad", type=float, default=0.30, help="vertical padding as fraction of pitch (keeps vowel marks)")
    ap.add_argument("--debug", action="store_true", help="save intermediate images")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    (out / "lines").mkdir(parents=True, exist_ok=True)

    img = load(a.image)
    if a.corners:
        img = warp_corners(img, [float(v) for v in a.corners.split(",")])

    gray = clean_gray(img)
    ink = binarize(gray)
    angle = 0.0
    if not a.no_deskew:
        angle = estimate_skew(ink)
        if abs(angle) > 0.1:
            img = rotate(img, angle, border=True)
            gray = clean_gray(img)
            ink = binarize(gray)

    pitch, spans = segment_lines(ink)
    scale = a.target_pitch / pitch
    H, W = gray.shape
    pad = int(pitch * a.pad)

    report = {"source": str(a.image), "size": [W, H], "skew_deg": round(angle, 2),
              "line_pitch_src_px": pitch, "scale": round(scale, 2), "lines": []}
    if pitch < MIN_PITCH_PX:
        report["WARNING"] = (f"Line pitch is only {pitch}px (< {MIN_PITCH_PX}px). Vowel marks are a few pixels wide: "
                             "upscaling cannot recover them. Re-shoot/re-scan at >= 300 dpi, flat, even light "
                             "(see README.md).")

    cv2.imwrite(str(out / "page_clean.png"), gray)
    cv2.imwrite(str(out / "page_binary.png"), 255 - ink)
    thumbs = []
    for i, (y0, y1) in enumerate(spans, 1):
        y0, y1 = max(0, y0 - pad), min(H, y1 + pad)
        g = gray[y0:y1]
        b = 255 - ink[y0:y1]
        name = f"line_{i:02d}"
        cv2.imwrite(str(out / "lines" / f"{name}.png"), upscale(g, scale))
        cv2.imwrite(str(out / "lines" / f"{name}_bw.png"), cv2.resize(b, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR))
        if a.halves:
            mid, ov = W // 2, int(W * 0.04)
            cv2.imwrite(str(out / "lines" / f"{name}_R.png"), upscale(g[:, mid - ov:], scale))   # right half first (RTL)
            cv2.imwrite(str(out / "lines" / f"{name}_L.png"), upscale(g[:, :mid + ov], scale))
        report["lines"].append({"n": i, "y": [int(y0), int(y1)], "sharpness": round(sharpness(g), 1)})
        thumbs.append(cv2.resize(g, (W // 2, max(1, (y1 - y0) // 2))))
    if a.debug:
        cv2.imwrite(str(out / "debug_flat.png"), flatten(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)))
    sheet = np.vstack(thumbs)
    cv2.imwrite(str(out / "contact_sheet.png"), sheet)
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "lines"}, ensure_ascii=False, indent=2))
    print(f"{len(spans)} lines -> {out}/lines/")


if __name__ == "__main__":
    sys.exit(main())
