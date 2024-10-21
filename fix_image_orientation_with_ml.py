import tensorflow as tf
from PIL import Image
import numpy as np

# Load the pre-trained MobileNetV2 model
model = tf.keras.applications.MobileNetV2(weights='imagenet', include_top=False,  
 input_shape=(224, 224, 3))

# Function to preprocess the image
def preprocess_image(image_path):
    img = Image.open(image_path).resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img

# Function to predict the orientation and fix the image
def fix_orientation(image_path, output_folder):
    img = preprocess_image(image_path)
    predictions = model.predict(img)
    predicted_class = np.argmax(predictions)

    # Map predicted class to rotation angle
    # orientation_mapping = {0: 'upright', 1: 'upside-down', 2: 'left-side', 3: 'right-side'}
    orientation_mapping = {0: 0, 1: 180, 2: 270, 3: 90}
    rotation_angle = orientation_mapping[predicted_class]

    # Load the image again to apply the rotation
    img = Image.open(image_path)
    rotated_img = img.rotate(rotation_angle)

    # Save the rotated image
    output_path = os.path.join(output_folder, os.path.basename(image_path))
    rotated_img.save(output_path)

# Example usage
input_folder = 'path/to/your/input/folder'
output_folder = 'path/to/your/output/folder'

for filename in os.listdir(input_folder):
    if filename.endswith(('.jpg', '.jpeg', '.png')):
        image_path = os.path.join(input_folder, filename)  

        fix_orientation(image_path, output_folder)
