# Reference - https://github.com/ternaus/check_orientation?tab=readme-ov-file


import os
from check_orientation.pre_trained_models import create_model

from iglovikov_helper_functions.dl.pytorch.utils import tensor_from_rgb_image
from iglovikov_helper_functions.utils.image_utils import load_rgb

import albumentations as albu

import numpy as np
import torch
import matplotlib.pyplot as plt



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

        fig, ax = plt.subplots(1, 4, figsize=(20,10))
        for i in range(4):
            ax[i].set_title(" ".join([str(round(tx, 2)) for tx in prediction[i]]))
            ax[i].imshow(np.rot90(image, i))
            ax[i].set_xticks([])
            ax[i].set_yticks([])

            plt.tight_layout()


def fix_image_orientation(input_folder_path):
    for filename in os.listdir(input_folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_path = os.path.join(input_folder_path, filename)
            fix_orientation(image_path, input_folder_path)


fix_image_orientation("MARRIAGE")
