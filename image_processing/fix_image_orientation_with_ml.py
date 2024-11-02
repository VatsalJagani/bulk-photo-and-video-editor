# Reference - https://github.com/ternaus/check_orientation?tab=readme-ov-file
import os
from check_orientation.pre_trained_models import create_model

import numpy as np
import torch
import albumentations as albu
from PIL import Image

from iglovikov_helper_functions.dl.pytorch.utils import tensor_from_rgb_image
from iglovikov_helper_functions.utils.image_utils import load_rgb

from image_processing.base_processor import ImagesProcessor


model = create_model("swsl_resnext50_32x4d")
model.eval()


transform = albu.Compose([albu.Resize(height=224, width=224), albu.Normalize(p=1)], p=1)


class AiBasedPhotoRotationProcessor(ImagesProcessor):
    def process(self):
        changed = 0
        unchanged = 0
        for file in self.images:
            if self.fix_orientation(file):
                changed += 1
            else:
                unchanged += 1
            self.increment_progress_var()

        self.result[0] = (changed, unchanged)
        self.result[1] = None


    def fix_orientation(self, image_path):
        image = load_rgb(image_path)

        temp = []
        for k in [0, 1, 2, 3]:
            x = transform(image=np.rot90(image, k))["image"]
            temp += [tensor_from_rgb_image(x)]

        with torch.no_grad():
            prediction = model(torch.stack(temp)).numpy()

        # Find the index of the maximum prediction for the original image
        original_prediction = prediction[0]  # Predictions for 0° rotation
        predicted_orientation_index = np.argmax(original_prediction)

        # Define the rotation mapping (0°, 90°, 180°, 270°)
        rotation_mapping = {0: 0, 1: 270, 2: 180, 3: 90}
        
        # Get the corresponding angle
        predicted_angle = rotation_mapping[predicted_orientation_index]

        print(f"image_path={image_path} -> {predicted_angle}")

        # Check if rotation is required
        if predicted_angle != 0:
            # Load the image and rotate
            img = Image.open(image_path)
            rotated_img = img.rotate(predicted_angle, expand=True)

            # Save the rotated image to the new temp file
            base, ext = os.path.splitext(image_path)
            new_image_path = f"{base}_rotated{ext}"
            rotated_img.save(new_image_path)
            # Rename the file to original name
            os.replace(new_image_path, image_path)
            return True
        else:
            return False
