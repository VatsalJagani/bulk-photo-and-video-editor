from PIL import Image

from image_processing.base_processor import ImagesProcessor, open_upright, save_image

# Never shrink the shorter side below this, so photos stay readable.
MIN_SIDE = 200


class ReduceImageSizeProcessor(ImagesProcessor):
    def process(self, reduction_factor=0.5):
        if not 0 < reduction_factor < 1:
            raise ValueError("Reduction factor must be between 0 and 1.")
        return super().process(reduction_factor)

    def process_image(self, image_path, reduction_factor=0.5):
        img, exif = open_upright(image_path)
        new_size = reduced_size(img.size, reduction_factor)
        if new_size == img.size:
            return False
        save_image(image_path, img.resize(new_size, Image.LANCZOS), exif)
        return True


def reduced_size(size, reduction_factor):
    """Scale *size* by *reduction_factor*, keeping its shape.

    The shorter side never drops below ``MIN_SIDE`` (unless it already was
    smaller), and both sides shrink by the same factor.
    """
    width, height = size
    shorter = min(width, height)
    factor = max(reduction_factor, min(1.0, MIN_SIDE / shorter))
    return max(1, round(width * factor)), max(1, round(height * factor))
