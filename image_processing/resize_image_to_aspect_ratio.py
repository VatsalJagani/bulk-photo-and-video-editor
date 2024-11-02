from PIL import Image
from image_processing.base_processor import ImagesProcessor


class ResizeImageToAspectRatioProcessor(ImagesProcessor):
    def process(self, target_aspect_ratio, stretch=True, handle_horizontal_vertical_gracefully=True):
        changed = 0
        unchanged = 0
        for file in self.images:
            if self.resize_to_aspect_ratio(file, target_aspect_ratio, stretch, handle_horizontal_vertical_gracefully):
                changed += 1
            else:
                unchanged += 1
            self.increment_progress_var()

        self.result[0] = (changed, unchanged)
        self.result[1] = None


    def resize_to_aspect_ratio(self, image_path, target_aspect_ratio, stretch=True, handle_horizontal_vertical_gracefully=True):
        # Open the original image
        img = Image.open(image_path)
        original_width, original_height = img.size
        original_aspect_ratio = original_width / original_height

        # Calculate target dimensions
        target_width, target_height = target_aspect_ratio

        if handle_horizontal_vertical_gracefully and \
            ((target_width > target_height and original_width < original_height) or \
            (target_width < target_height and original_width > original_height)):
            target_height, target_width = target_aspect_ratio

        target_aspect_ratio = target_width / target_height

        # Check if the original aspect ratio matches the target aspect ratio
        if original_aspect_ratio == target_aspect_ratio:
            return False

        img_resized = None
        if stretch:
            # Stretch the image to match the target aspect ratio
            new_width = original_width
            new_height = int(new_width / target_aspect_ratio)
            img_resized = img.resize((new_width, new_height), Image.LANCZOS)
        else:
            # Crop the image to match the target aspect ratio
            if original_aspect_ratio > target_aspect_ratio:
                # Original is wider, calculate new height
                new_height = original_height
                new_width = int(new_height * target_aspect_ratio)
            else:
                # Original is taller, calculate new width
                new_width = original_width
                new_height = int(new_width / target_aspect_ratio)
            
            # Resize the image to the new dimensions
            img_resized = img.resize((new_width, new_height), Image.LANCZOS)
            
            # Calculate the cropping box
            left = (new_width - original_width) // 2
            top = (new_height - original_height) // 2
            right = left + original_width
            bottom = top + original_height

            img_resized = img_resized.crop((left, top, right, bottom))

        # img_resized.save(image_path)  #, quality=95)
        self.resave_image(image_path, img_resized)
        return True
