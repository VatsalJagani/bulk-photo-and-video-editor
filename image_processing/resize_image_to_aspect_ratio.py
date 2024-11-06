from PIL import Image, ImageOps
from image_processing.base_processor import ImagesProcessor


RESIZE_STRATEGY_CROP = "RESIZE_STRATEGY_CROP"
RESIZE_STRATEGY_BLANK_SIDES = "RESIZE_STRATEGY_BLANK_SIDES"
RESIZE_STRATEGY_STRETCH = "RESIZE_STRATEGY_STRETCH"


class ResizeImageToAspectRatioProcessor(ImagesProcessor):
    def process(self, target_aspect_ratio, resize_strategy=RESIZE_STRATEGY_CROP, match_exact_size=False, handle_horizontal_vertical_gracefully=True):
        changed = 0
        unchanged = 0
        for file in self.images:
            if self.resize_to_aspect_ratio(file, target_aspect_ratio, resize_strategy, match_exact_size, handle_horizontal_vertical_gracefully):
                changed += 1
            else:
                unchanged += 1
            self.increment_progress_var()

        self.result[0] = (changed, unchanged)
        self.result[1] = None


    def resize_to_aspect_ratio(self, image_path, target_aspect_ratio, resize_strategy=RESIZE_STRATEGY_CROP, match_exact_size=False, handle_horizontal_vertical_gracefully=True):
        # Open the original image
        img = Image.open(image_path)
        img = ImageOps.exif_transpose(img)
        original_width, original_height = img.size
        original_aspect_ratio = original_width / original_height

        # Calculate target dimensions
        target_width, target_height = target_aspect_ratio

        if handle_horizontal_vertical_gracefully and \
            ((target_width > target_height and original_width < original_height) or \
            (target_width < target_height and original_width > original_height)):
            target_height, target_width = target_aspect_ratio

        target_aspect_ratio = target_width / target_height


        img_resized = None

        # Check if the original aspect ratio matches the target aspect ratio
        if original_aspect_ratio == target_aspect_ratio:
            if not match_exact_size or target_width == original_width:
                return False
            else:
                img_resized = img

        # Different aspect ratio - Match the Aspect ratio first with various options
        else:
            if resize_strategy == RESIZE_STRATEGY_STRETCH:
                # Stretch the image to match the target aspect ratio
                new_width = original_width
                new_height = int(new_width / target_aspect_ratio)
                img_resized = img.resize((new_width, new_height), Image.LANCZOS)

            elif resize_strategy == RESIZE_STRATEGY_CROP:
                # If the original aspect ratio is greater than the target aspect ratio, crop the width
                if original_aspect_ratio > target_aspect_ratio:
                    # Original is wider, calculate new width
                    new_width = int(original_height * target_aspect_ratio)
                    new_height = original_height
                    
                    # Crop equally from both sides
                    left = (original_width - new_width) // 2
                    right = left + new_width
                    img_resized = img.crop((left, 0, right, new_height))

                # If the original aspect ratio is less than the target aspect ratio, crop the height
                else:
                    # Original is taller, calculate new height
                    new_height = int(original_width / target_aspect_ratio)
                    new_width = original_width
                    
                    # Crop equally from top and bottom
                    top = (original_height - new_height) // 2
                    bottom = top + new_height
                    img_resized = img.crop((0, top, new_width, bottom))

            elif resize_strategy == RESIZE_STRATEGY_BLANK_SIDES:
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
                left = round((new_width - original_width) / 2)
                top = round((new_height - original_height) / 2)
                right = left + original_width
                bottom = top + original_height

                img_resized = img_resized.crop((left, top, right, bottom))

        if match_exact_size:
            # Down or Up Sampling (fixed Image size)
            img_resized = img_resized.resize((target_width, target_height), Image.LANCZOS)

        # Save the image
        self.resave_image(image_path, img_resized, img)
        return True
