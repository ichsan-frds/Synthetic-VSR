import subprocess
import shutil
from pathlib import Path

INPUT_ROOT = Path("dataset")
OUTPUT_ROOT = Path("dataset_processed")

SCALE = 2

def downsample_ffmpeg(input_img, output_img):
    cmd = [
        "ffmpeg",
        "-loglevel", "error",
        "-y",
        "-i", str(input_img),
        "-vf", f"scale=iw/{SCALE}:ih/{SCALE}:flags=bicubic",
        str(output_img)
    ]
    subprocess.run(cmd)


def process_sequence(seq_name, img_paths, dataset_name):

    hr_dir = OUTPUT_ROOT / dataset_name / seq_name / "HR"
    lr_dir = OUTPUT_ROOT / dataset_name / seq_name / "LR"

    hr_dir.mkdir(parents=True, exist_ok=True)
    lr_dir.mkdir(parents=True, exist_ok=True)

    print(f"Processing {dataset_name} sequence: {seq_name}")

    img_paths = sorted(img_paths)

    for img in img_paths:

        filename = img.name

        hr_path = hr_dir / filename
        lr_path = lr_dir / filename

        if hr_path.exists() and lr_path.exists():
            print(f"  [SKIP] {filename}")
            continue

        print(f"[PROC] {filename}")

        if not hr_path.exists():
            shutil.copy(str(img), str(hr_path))

        if not lr_path.exists():
            downsample_ffmpeg(hr_path, lr_path)

print("SYNTHIA")

synthia_root = INPUT_ROOT / "SYNTHIA"

for stereo in synthia_root.iterdir():

    if not stereo.is_dir():
        continue

    for omni in stereo.iterdir():

        imgs = list(omni.glob("*.png"))

        if not imgs:
            continue

        seq_name = f"{omni.name}_{stereo.name}"

        process_sequence(seq_name, imgs, "SYNTHIA")

print("VKITTI")

vkitti1_root = INPUT_ROOT / "VKITTI"

for scene in vkitti1_root.iterdir():

    if not scene.is_dir():
        continue

    for variation in scene.iterdir():

        imgs = list(variation.glob("*.png"))

        if not imgs:
            continue

        seq_name = f"{scene.name}_{variation.name}"

        process_sequence(seq_name, imgs, "VKITTI")

print("VKITTI2")

vkitti2_root = INPUT_ROOT / "VKITTI2"

for scene in vkitti2_root.iterdir():

    if not scene.is_dir():
        continue

    for variation in scene.iterdir():

        rgb_root = variation / "frames" / "rgb"

        if not rgb_root.exists():
            continue

        for cam in rgb_root.iterdir():

            seq_name = f"{scene.name}_{variation.name}_{cam.name}"

            imgs = list(cam.glob("*.jpg"))

            if imgs:
                process_sequence(seq_name, imgs, "VKITTI2")

print("Preprocessing selesai!")