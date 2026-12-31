from pathlib import Path

from PIL import Image
from rembg import remove, new_session

session = new_session("u2net")


SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".webp"}


def prepare_cutouts(input_dir: Path, output_dir: Path):
    image_folder = Path(input_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for img_path in image_folder.iterdir():
        if not img_path.is_file():
            continue

        if img_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        try:
            print(f"Processing: {img_path.name}")

            with Image.open(img_path) as img:

                # Converts it into RGBA
                rgba_img = img.convert("RGBA")
                
                # Remove the background
                cutout = remove(rgba_img, session=session)
                assert isinstance(cutout, Image.Image)

                # Remove the empty space
                bbox = cutout.getbbox()

                if bbox is None:
                    print(f"Skipping empty image: {img_path.name}")
                    continue

                cutout = cutout.crop(bbox)

                # Save the image in .png format
                output_file = output_dir / f"{img_path.stem}.png"
                cutout.save(output_file, format="PNG")

                print(f"Saved: {output_file.name}")
        except Exception as err:
            print(f"Error processing {img_path.name}: {err}")
               




if __name__ == "__main__":
    root_path = Path(__file__).resolve().parent.parent
    inputs_path = root_path / "inputs"
    output_path = root_path / "output/cutouts"

    prepare_cutouts(inputs_path, output_path)