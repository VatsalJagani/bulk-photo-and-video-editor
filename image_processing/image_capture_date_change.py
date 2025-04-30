import copy
from PIL import Image
import piexif
import datetime
from image_processing.base_processor import ImagesProcessor


class ImageCapturedDateChangeProcessor(ImagesProcessor):
    def process(self, updated_captured_date: str):  # Format: YYYY-MM-DD
        _updated_captured_date = datetime.datetime.strptime(
            updated_captured_date.strip(), "%Y-%m-%d"
            ).date()

        changed = 0
        unchanged = 0
        for file in self.images:
            if self.update_image_captured_date(file, _updated_captured_date):
                changed += 1
            else:
                unchanged += 1
            self.increment_progress_var()

        self.result[0] = (changed, unchanged)
        self.result[1] = None


    def update_image_captured_date(self, image_path, updated_captured_date):
        try:
            img = Image.open(image_path)

            # Only process if EXIF data exists
            with open(image_path, "rb") as f:
                img_bytes = f.read()

            try:
                exif_dict = piexif.load(img_bytes)
                print(f"EXIF data loaded successfully. {exif_dict}")
            except Exception as e:
                print(f"Could not load EXIF data: {e}")
                return False

            # Get original DateTimeOriginal or fallback
            original_dt_bytes = exif_dict["Exif"].get(piexif.ExifIFD.DateTimeOriginal)
            if original_dt_bytes:
                # Use existing time
                original_dt = original_dt_bytes.decode("utf-8")  # Format: YYYY:MM:DD HH:MM:SS
                _, time_str = original_dt.split(" ")
            else:
                # No original time found; use midnight
                print("No original capture date found in EXIF. Defaulting to midnight.")
                time_str = "00:00:00"

            new_dt_str = updated_captured_date.strftime("%Y:%m:%d") + " " + time_str
            new_dt_bytes = new_dt_str.encode("utf-8")

            # Set the new date
            exif_dict["Exif"][piexif.ExifIFD.DateTimeOriginal] = new_dt_bytes
            exif_dict["Exif"][piexif.ExifIFD.DateTimeDigitized] = new_dt_bytes
            exif_dict["0th"][piexif.ImageIFD.DateTime] = new_dt_bytes

            # Save to new file
            exif_bytes = piexif.dump(exif_dict)

            img_updated = copy.deepcopy(img)
            self.resave_image(image_path, img_updated, img, exif_dict=exif_bytes)
            return True

        except Exception as e:
            print(f"Failed to update image {image_path}: {e}")
            return False
