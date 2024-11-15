import os
from PIL import Image, ImageOps
from image_processing.base_processor import ImagesProcessor


class SeparateHorizontalVerticalImagesProcessor(ImagesProcessor):
    def process(self):
        horizontal = 0
        vertical = 0
        for file in self.images:
            if self.rename_vertical_horizontal_photos_with_prefix(file) == "h_":
                horizontal += 1
            else:
                vertical += 1
            self.increment_progress_var()

        self.result[0] = (horizontal, vertical)
        self.result[1] = None


    def rename_vertical_horizontal_photos_with_prefix(self, image_path):
        img = Image.open(image_path)
        img = ImageOps.exif_transpose(img)
        width, height = img.size
        img.close()

        directory, filename = os.path.split(image_path)
        name, ext = os.path.splitext(filename)

        prefix = ""

        if width > height:
            # Image is horizontal
            prefix = "h_"
        else:
            # Image is vertical
            prefix = "v_"
        
        # TODO - do not change file name again if already has prefix available
        if not filename.startswith(prefix):
            new_filename = f"{prefix}{name}{ext}"
            new_file_path = os.path.join(directory, new_filename)
            os.rename(image_path, new_file_path)
        return prefix
