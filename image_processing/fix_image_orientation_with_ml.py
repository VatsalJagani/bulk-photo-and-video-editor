# Reference - https://github.com/ternaus/check_orientation?tab=readme-ov-file


import os
from check_orientation.pre_trained_models import create_model

import numpy as np
import torch
import albumentations as albu
from PIL import Image

from iglovikov_helper_functions.dl.pytorch.utils import tensor_from_rgb_image
from iglovikov_helper_functions.utils.image_utils import load_rgb



model = create_model("swsl_resnext50_32x4d")
model.eval()


transform = albu.Compose([albu.Resize(height=224, width=224), albu.Normalize(p=1)], p=1)


def fix_orientation(image_path, input_folder_path):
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
        # Create a new folder within the input folder
        output_folder = os.path.join(input_folder_path, 'fixed_images')
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)

        output_path = os.path.join(output_folder, os.path.basename(image_path))

        # # Load the image and rotate
        img = Image.open(image_path)
        rotated_img = img.rotate(predicted_angle, expand=True)
        rotated_img.save(output_path)

        # rotated_image = np.rot90(image, predicted_orientation_index)
        # cv2.imwrite(output_path, rotated_image)
    else:
        print("Image does not require rotation.")



def fix_image_orientation(input_folder_path):
    for filename in os.listdir(input_folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_path = os.path.join(input_folder_path, filename)
            fix_orientation(image_path, input_folder_path)


# fix_image_orientation("images")
