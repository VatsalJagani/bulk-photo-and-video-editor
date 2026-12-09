import os

from PIL import Image, ImageOps

from image_processing.base_processor import ImagesProcessor

PREFIXES = ("h_", "v_")


class SeparateHorizontalVerticalImagesProcessor(ImagesProcessor):
    """Prefix each photo's name with ``h_`` (landscape) or ``v_`` (portrait).

    Returns ``(horizontal, vertical, failed)``.
    """

    def process(self):
        horizontal = vertical = failed = 0
        for image_path in self.images:
            try:
                if self.rename_with_orientation_prefix(image_path) == "h_":
                    horizontal += 1
                else:
                    vertical += 1
            except Exception:
                failed += 1
                self.logger.exception("Could not rename %s", image_path)
            self.done += 1
        return horizontal, vertical, failed

    def rename_with_orientation_prefix(self, image_path):
        with Image.open(image_path) as img:
            # Size as shown on screen, after the camera's rotation flag.
            width, height = ImageOps.exif_transpose(img).size

        prefix = "h_" if width > height else "v_"
        directory, filename = os.path.split(image_path)
        if filename.startswith(prefix):
            return prefix

        # A photo renamed before and since rotated gets its prefix swapped,
        # not a second one ("v_h_...").
        base = filename[2:] if filename.startswith(PREFIXES) else filename
        new_path = os.path.join(directory, prefix + base)
        if os.path.exists(new_path):
            raise FileExistsError(f"{new_path} already exists")
        os.rename(image_path, new_path)
        return prefix
