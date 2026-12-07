import datetime

import piexif

from image_processing.base_processor import ImagesProcessor

# piexif can only write EXIF into these formats without re-encoding.
EXIF_WRITABLE = (".jpg", ".jpeg")


def parse_date(value):
    """Parse ``YYYY-MM-DD``, raising ``ValueError`` with a readable message."""
    try:
        return datetime.datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Use the date format YYYY-MM-DD, for example 2026-02-14.")


class ImageCapturedDateChangeProcessor(ImagesProcessor):
    def process(self, updated_captured_date):
        if isinstance(updated_captured_date, str):
            updated_captured_date = parse_date(updated_captured_date)
        return super().process(updated_captured_date)

    def process_image(self, image_path, updated_captured_date):
        """Set the capture date, keeping each photo's own time of day.

        Only the EXIF block is rewritten, so the picture itself is not
        compressed again and loses no quality.
        """
        if not image_path.lower().endswith(EXIF_WRITABLE):
            self.logger.info("Skipping %s: only JPEG photos carry a date", image_path)
            return False

        exif_dict = piexif.load(image_path)
        original = exif_dict["Exif"].get(piexif.ExifIFD.DateTimeOriginal)
        time_str = "00:00:00"
        if original:
            parts = original.decode("utf-8", "replace").split(" ")
            if len(parts) == 2:
                time_str = parts[1]

        new_value = f"{updated_captured_date:%Y:%m:%d} {time_str}".encode()
        if original == new_value:
            return False

        exif_dict["Exif"][piexif.ExifIFD.DateTimeOriginal] = new_value
        exif_dict["Exif"][piexif.ExifIFD.DateTimeDigitized] = new_value
        exif_dict["0th"][piexif.ImageIFD.DateTime] = new_value
        # Some cameras write a thumbnail piexif cannot re-save; drop it then.
        try:
            exif_bytes = piexif.dump(exif_dict)
        except Exception:
            exif_dict["thumbnail"] = None
            exif_dict["1st"] = {}
            exif_bytes = piexif.dump(exif_dict)

        piexif.insert(exif_bytes, image_path)
        return True
