from PIL import Image
from image_processing.base_processor import ImagesProcessor

class ReduceImageSizeProcessor(ImagesProcessor):
    def process(self, reduction_factor=0.5):
        changed = 0
        unchanged = 0
        for file in self.images:
            if self.reduce_image_size(file, reduction_factor):
                changed += 1
            else:
                unchanged += 1
            self.increment_progress_var()
        self.result[0] = (changed, unchanged)
        self.result[1] = None

    def reduce_image_size(self, image_path, reduction_factor=0.5):
        try:
            img = Image.open(image_path)
            # Preserve EXIF if present
            exif_data = img.info.get('exif') if 'exif' in img.info else None
            img = img.convert('RGB')
            original_width, original_height = img.size
            # Minimum size: 200 pixels (to avoid unreadable images)
            new_width = max(200, int(original_width * reduction_factor))
            new_height = max(200, int(original_height * reduction_factor))
            # Only skip if reduction factor is invalid
            if reduction_factor <= 0 or reduction_factor >= 1:
                self.logger.warning(f"Skipping {image_path}: invalid reduction factor.")
                img.close()
                return False
            # Resize with antialiasing for quality
            resized_img = img.resize((new_width, new_height), Image.LANCZOS)
            self.resave_image(image_path, resized_img, img, exif_data)
            return True
        except Exception as e:
            self.logger.error(f"Failed to reduce size for {image_path}: {e}")
            return False
