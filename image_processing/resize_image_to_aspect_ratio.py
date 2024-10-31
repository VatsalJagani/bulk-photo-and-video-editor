from PIL import Image


def resize_to_aspect_ratio(image_path, target_aspect_ratio, stretch=False, output_path=None):
    # Open the original image
    img = Image.open(image_path)
    original_width, original_height = img.size
    original_aspect_ratio = original_width / original_height
    
    # Calculate target dimensions
    target_width, target_height = target_aspect_ratio
    target_aspect_ratio = target_width / target_height
    
    # Check if the original aspect ratio matches the target aspect ratio
    if original_aspect_ratio == target_aspect_ratio:
        print("Original image aspect ratio matches the target aspect ratio. No changes made.")
        if output_path:
            img.save(output_path)
        return img
    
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
    
    # Save the resized image if output path is provided
    if output_path:
        img_resized.save(output_path, quality=95)
    
    return img_resized


# resize_to_aspect_ratio("images/0.jpeg", (3, 10), stretch=True, output_path="output_image.jpg")
