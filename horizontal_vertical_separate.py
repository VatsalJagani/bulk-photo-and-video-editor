import os
from PIL import Image

def separate_photos(input_folder):
    """Separates horizontal and vertical photos from an input folder into subfolders.

    Args:
        input_folder: The path to the input folder containing the photos.
    """

    horizontal_folder = os.path.join(input_folder, 'horizontal')
    vertical_folder = os.path.join(input_folder, 'vertical')

    if not os.path.exists(horizontal_folder):
        os.makedirs(horizontal_folder)
    if not os.path.exists(vertical_folder):
        os.makedirs(vertical_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith(('.jpg', '.jpeg', '.png')):
            file_path = os.path.join(input_folder, filename)
            img = Image.open(file_path)
            width, height = img.size

            if width > height:
                # Image is horizontal
                new_path = os.path.join(horizontal_folder, filename)
                os.rename(file_path, new_path)
            else:
                # Image is vertical
                new_path = os.path.join(vertical_folder, filename)
                os.rename(file_path, new_path)

if __name__ == '__main__':
    input_folder = 'path/to/your/input/folder'

    separate_photos(input_folder)
