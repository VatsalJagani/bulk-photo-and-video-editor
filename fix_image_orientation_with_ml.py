import tensorflow as tf
from PIL import Image
import numpy as np
import os


# Load the pre-trained MobileNetV2 model
model = tf.keras.applications.MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))


# Function to preprocess the image
def preprocess_image(image_path):
    img = Image.open(image_path).resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img


# Function to predict the orientation and fix the image
def fix_orientation(image_path, input_folder):
    img = preprocess_image(image_path)
    predictions = model.predict(img)
    predicted_class = np.argmax(predictions)

    # Map predicted class to rotation angle
    orientation_mapping = {0: 0, 1: 180, 2: 270, 3: 90}
    rotation_angle = orientation_mapping[predicted_class]

    # Load the image and rotate
    img = Image.open(image_path)
    rotated_img = img.rotate(rotation_angle)

    # Create a new folder within the input folder
    output_folder = os.path.join(input_folder, 'fixed_images')
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Save the rotated image to the new folder
    output_path = os.path.join(output_folder, os.path.basename(image_path))
    rotated_img.save(output_path)



def fix_image_orientation(input_folder_path):
    for filename in os.listdir(input_folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_path = os.path.join(input_folder_path, filename)
            fix_orientation(image_path, input_folder_path)


fix_image_orientation("MARRIAGE")
