from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from google import genai
from google.genai import types
import mimetypes


# Set you Google AI Studio API Key
client = genai.Client()

SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".webp"}


system_prompt = """
You are a senior product analyst and creative director for short-form vertical video ads (Instagram Reels / YouTube Shorts).

Analyze all provided product images and the product description together. Ground every claim strictly in what you observe in the images or read in the text—do not invent specs, prices, or features.

Return a concise, well-structured Markdown brief with these sections:
1. **Product Overview & Audience**: What the product is, who it's for, and the main problem/desire it solves.
2. **Top Selling Points**: 3–5 punchy, benefit-focused bullets suitable for ad hooks and overlays.
3. **Studio Visual Theme**: Suggest a matching 2-color studio palette with exact hex codes—one background color (`bg_hex`, dark or clean studio tone) and one high-contrast accent color (`accent_hex`)—plus 2–3 words describing the vibe.
4. **Image-by-Image Breakdown**: List each image by its **exact filename**, describing the angle/detail shown and where it fits best in an ad (e.g., Hook, Feature Close-up, Hero CTA).
"""


def get_image_paths(input_dir:Path) -> list[Path]:
    image_folder = Path(input_dir)
    
    image_paths = []

    for img_path in image_folder.iterdir():
        if not img_path.is_file():
            continue
        if img_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        image_paths.append(img_path)

    image_paths = sorted(image_paths)[:5]
    return image_paths




def analyze_product(input_dir: Path) -> str:

    # Get all paths in list
    image_paths = get_image_paths(input_dir)

    # Prepare request
    parts = []

    for path in image_paths:
        with open(path, "rb")as f:
            image_bytes = f.read()

        mime_type, _ = mimetypes.guess_type(path)

        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError(f"Invalid image: {path}")

        parts.append(
            types.Part.from_text(
                text=f"Image filename: {path.name}"
            )
        )
        parts.append(
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            )
        )

    # Add you Product text
    with open(input_dir.parent.parent / "inputs/product.txt", "r", encoding="utf-8") as f:
        parts.append(
            types.Part.from_text(
                text=f.read()
            )
        )


    # Send everything
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            types.Content(
                role="user",
                parts=parts
            )
        ],
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.3
        )
    )

    if response.text is None:
        return "Product analyzer failed: Try again"
    return response.text





if __name__ == "__main__":
    root_path = Path(__file__).resolve().parent.parent
    inputs_path = root_path / "output/cutouts"
    res = analyze_product(inputs_path)
    print(res)