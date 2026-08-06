import base64
from pathlib import Path


def image_to_base64(image_path):
    """
    Convert an image file into a Base64 string.
    """

    path = Path(image_path)

    if not path.exists():
        return None

    with open(path, "rb") as image:
        return base64.b64encode(image.read()).decode()
