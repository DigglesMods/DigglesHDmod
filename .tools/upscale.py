"""Upscale an original Diggles/Wiggles texture (TGA with alpha) for the HD mod.

Colour channels: realesrgan-ncnn-vulkan with the model remacri-4x.
Alpha channel:   plain bicubic upscale of the original alpha (keeps masks clean).

Requirements:
  - Python 3 with Pillow (pip install pillow)
  - realesrgan-ncnn-vulkan (Windows/Linux/macOS build with models folder):
    https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0
    Pass its exe with --esrgan or set the environment variable REALESRGAN.
  - model remacri-4x.param + remacri-4x.bin from
    https://github.com/upscayl/upscayl/tree/main/resources/models
    copied into the "models" folder next to realesrgan-ncnn-vulkan

Examples:
  # whole texture, x4 (256 -> 1024)
  python .tools/upscale.py Game/Data/Texture/m256/foo.tga Data/Texture/m256/foo.tga

  # super HD, x8 (two x4 passes = x16, then downscaled to x8)
  python .tools/upscale.py --scale 8 orig.tga Data_superHD/Texture/m256/foo.tga

  # replace only a region (original pixel coords) inside an existing HD texture,
  # e.g. a translated sign, so the rest stays identical to the other languages
  python .tools/upscale.py --base Data_ru/Texture/m256/foo.tga --region 0,128,98,256 \
      orig_de.tga Data_de/Texture/m256/foo.tga
"""
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import Image


def esrgan_x4(exe, model, src, dst):
    models = os.path.join(os.path.dirname(os.path.abspath(exe)), "models")
    subprocess.run([exe, "-i", src, "-o", dst, "-n", model, "-s", "4", "-m", models],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def upscale_rgb(exe, model, rgb, scale):
    passes = 1
    while 4 ** passes < scale:
        passes += 1
    with tempfile.TemporaryDirectory() as tmp:
        cur = os.path.join(tmp, "in0.png")
        rgb.save(cur)
        for i in range(passes):
            nxt = os.path.join(tmp, f"in{i + 1}.png")
            esrgan_x4(exe, model, cur, nxt)
            cur = nxt
        out = Image.open(cur).convert("RGB")
        out.load()
    target = (rgb.width * scale, rgb.height * scale)
    return out if out.size == target else out.resize(target, Image.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="original texture (TGA)")
    p.add_argument("output", help="output texture (TGA)")
    p.add_argument("--scale", type=int, default=4, help="4 (default), 8 or 16; must be a power of 2")
    p.add_argument("--model", default="remacri-4x",
                   help="ncnn model name in the models folder (default remacri-4x, best on small text)")
    p.add_argument("--esrgan", default=os.environ.get("REALESRGAN", "realesrgan-ncnn-vulkan"),
                   help="path to realesrgan-ncnn-vulkan executable")
    p.add_argument("--base", help="existing HD texture; only --region is replaced in it")
    p.add_argument("--region", help="x0,y0,x1,y1 in original pixel coordinates (requires --base)")
    a = p.parse_args()
    if a.scale & (a.scale - 1) or a.scale < 2:
        sys.exit("--scale must be a power of 2")
    if bool(a.base) != bool(a.region):
        sys.exit("--base and --region must be used together")

    src = Image.open(a.input).convert("RGBA")
    target = (src.width * a.scale, src.height * a.scale)
    rgb = upscale_rgb(a.esrgan, a.model, src.convert("RGB"), a.scale)
    alpha = src.getchannel("A").resize(target, Image.BICUBIC)
    result = Image.merge("RGBA", (*rgb.split(), alpha))

    if a.base:
        base = Image.open(a.base).convert("RGBA")
        if base.size != target:
            sys.exit(f"--base is {base.size}, expected {target} for --scale {a.scale}")
        x0, y0, x1, y1 = (int(v) * a.scale for v in a.region.split(","))
        base.paste(result.crop((x0, y0, x1, y1)), (x0, y0))
        result = base

    # uncompressed 32 bit TGA, like the original game files
    result.save(a.output, compression=None)
    print(f"{a.output}: {result.size[0]}x{result.size[1]}")


if __name__ == "__main__":
    main()
