import os
import threading
import tkinter as tk
from tkinter import ttk
from tkinterdnd2 import TkinterDnD, DND_FILES

from image_processing.fix_image_orientation_with_ml import AiBasedImageRotationProcessor
from image_processing.resize_image_to_aspect_ratio import ResizeImageToAspectRatioProcessor, RESIZE_STRATEGY_CROP, RESIZE_STRATEGY_BLANK_SIDES, RESIZE_STRATEGY_STRETCH
from image_processing.horizontal_vertical_separate import SeparateHorizontalVerticalImagesProcessor
from image_processing.image_capture_date_change import ImageCapturedDateChangeProcessor
from image_processing.reduce_image_size import ReduceImageSizeProcessor


import logger_manager
logger = logger_manager.setup_logging("app")
logger.info("App Started.")


root = TkinterDnD.Tk()
root.title('Bulk Photo Modification')
root.geometry('600x600')
root.config(bg='#f0f0f0')


folder_path = tk.StringVar()   # Folder path
info_msg = tk.StringVar()   # Success msg
success_msg = tk.StringVar()   # Success msg
failure_msg = tk.StringVar()   # Failure msg
resize_strategy_var = tk.StringVar(value=RESIZE_STRATEGY_CROP)
resize_aspect_ratio_var = tk.StringVar(value="15360*8640")  # Aspect ratio / width-height input
resize_is_fixed_size_var = tk.BooleanVar(value=False)
captured_date_change_var = tk.StringVar(value="2023-10-01")  # Captured date change input
progress_bar_var = tk.DoubleVar()
progress_label_var = tk.StringVar()
reduce_size_factor_var = tk.StringVar(value="0.5")  # Reduction factor input




def drag_and_drop(event):
    _path = event.data.strip()
    _path = _path.strip("{}")
    folder_path.set(_path)



# Photos bulk change options
def _get_folder_path():
    print("_get_folder_path")
    _path = folder_path.get()
    if not _path:
        info_msg.set("")
        success_msg.set("")
        failure_msg.set("No folder path provided.")
        return

    if not os.path.isdir(_path):
        info_msg.set("")
        success_msg.set("")
        failure_msg.set("Provided path is not a folder.")
        return

    return _path


def _get_images(dir_path):
    # converting dir_path to platform specific path, for example D:/Abc will be converted to D:\Abc on Windows platform
    dir_path = os.path.normpath(dir_path)
    if not os.path.isdir(dir_path):
        info_msg.set("")
        success_msg.set("")
        failure_msg.set("Provided path is not a folder.")
        return []
    return [os.path.join(dir_path, filename) 
            for filename in os.listdir(dir_path)
            if filename.lower().endswith(('.jpg', '.jpeg', '.png'))]


def _process_images_with_progress_bar(dir_path, image_processor_cls, callback_function, extra_function_args=()):
    print("_process_images_with_progress_bar")
    images = _get_images(dir_path)

    progress_bar_var.set(0)  # Reset progress bar
    progress_label_var.set("Starting...")

    # Start background thread for processing
    result = [None, None]
    image_processor_obj = image_processor_cls(logger, images, progress_bar_var, progress_label_var, result)
    thread = threading.Thread(target=image_processor_obj.process, args=extra_function_args)
    thread.start()

    def check_thread():
        if thread.is_alive():
            root.after(500, check_thread)
        else:
            callback_function(result[0], result[1])

    # Update the UI
    root.after(500, check_thread)
    print("end _process_images_with_progress_bar")



def photo_ai_rotate_callback_function(success, error):
    info_msg.set("")
    if error:
        failure_msg.set(error)
        success_msg.set("")
    else:
        changed, unchanged = success
        failure_msg.set("")
        success_msg.set(f"Successfully AI rotated {changed} images. While no change on {unchanged} images.")


def photos_ai_rotate():
    print("photos_ai_rotate")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"AI based photos rotation in progress - {_path}")
    success_msg.set("")
    failure_msg.set("")
    _process_images_with_progress_bar(_path, AiBasedImageRotationProcessor, photo_ai_rotate_callback_function)



def photo_resize_callback_function(success, error):
    info_msg.set("")
    if error:
        failure_msg.set(error)
        success_msg.set("")
    else:
        changed, unchanged = success
        failure_msg.set("")
        success_msg.set(f"Successfully resized {changed} images. While no change on {unchanged} images.")


def photos_resize():
    print("photos_resize")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Photo Resizing is in progress - {_path}")
    success_msg.set("")
    failure_msg.set("")

    try:
        l = resize_aspect_ratio_var.get().split("*")
        width = int(l[0].strip())
        height = int(l[1].strip())
    except:
        print(f"Unable to read the aspect ratio - {resize_aspect_ratio_var.get()}")
        width, height = 15360, 8640

    _process_images_with_progress_bar(_path, ResizeImageToAspectRatioProcessor, photo_resize_callback_function, extra_function_args=((width, height), resize_strategy_var.get(), resize_is_fixed_size_var.get(),))



def photo_horizontal_vertical_separate_callback_function(success, error):
    info_msg.set("")
    if error:
        failure_msg.set(error)
        success_msg.set("")
    else:
        horizontal, vertical = success
        failure_msg.set("")
        success_msg.set(f"Successfully separated horizontal ({horizontal}) and vertical ({vertical}) photos.")


def photos_horizontal_vertical_separate():
    print("photos_horizontal_vertical_separate")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Separating horizontal and vertical photos progress - {_path}")
    success_msg.set("")
    failure_msg.set("")
    _process_images_with_progress_bar(_path, SeparateHorizontalVerticalImagesProcessor, photo_horizontal_vertical_separate_callback_function)


def photo_captured_date_change_callback_function(success, error):
    info_msg.set("")
    if error:
        failure_msg.set(error)
        success_msg.set("")
    else:
        changed, unchanged = success
        failure_msg.set("")
        success_msg.set(f"Successfully changed captured date of {changed} images. While no change on {unchanged} images.")


def photos_captured_date_change():
    print("photos_captured_date_change")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Updating Image Capturing Date progress - {_path}")
    success_msg.set("")
    failure_msg.set("")
    _process_images_with_progress_bar(_path, ImageCapturedDateChangeProcessor, photo_captured_date_change_callback_function, extra_function_args=(captured_date_change_var.get(),))


def photo_reduce_size_callback_function(success, error):
    info_msg.set("")
    if error:
        failure_msg.set(error)
        success_msg.set("")
    else:
        changed, unchanged = success
        failure_msg.set("")
        success_msg.set(f"Successfully reduced size of {changed} images. While no change on {unchanged} images.")

def photos_reduce_size():
    print("photos_reduce_size")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Reducing image size in progress - {_path}")
    success_msg.set("")
    failure_msg.set("")

    try:
        reduction_factor = float(reduce_size_factor_var.get())
    except:
        reduction_factor = 0.5

    _process_images_with_progress_bar(_path, ReduceImageSizeProcessor, photo_reduce_size_callback_function, extra_function_args=(reduction_factor,))



# Header Label
header_label = tk.Label(root, text='Selected Path of the Folder', bg='#f0f0f0', font=('Arial', 12))
header_label.pack(anchor=tk.NW, padx=10, pady=(10, 0))

# Folder Path Display
path_label = tk.Label(root, textvariable=folder_path, bg='#d9edf7', relief=tk.SUNKEN, width=60)
path_label.pack(anchor=tk.NW, padx=(10, 5), pady=(0, 10))

# Create a LabelFrame for drag-and-drop
lframe = tk.LabelFrame(root, text='', bg='#d9edf7', height=80)
lframe.pack(fill=tk.X, padx=10, pady=10)

# Drag-and-Drop Instruction
d_box = tk.Label(lframe, bg='#d9edf7', text='Drag and Drop the folder with Photos here', height=3, anchor='center')
d_box.pack(fill=tk.X, padx=10, pady=10)

# Set up the drag-and-drop functionality
lframe.drop_target_register(DND_FILES)
lframe.dnd_bind('<<Drop>>', drag_and_drop)

# Success and Failure Messages
info_label = tk.Label(root, textvariable=info_msg, bg='#d9edf7', width=60)
info_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 0))

success_label = tk.Label(root, textvariable=success_msg, bg='#d4edda', width=60)
success_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 0))

failure_label = tk.Label(root, textvariable=failure_msg, bg='#f8d7da', width=60)
failure_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 10))

# Progress Bar & Label
progress_label = ttk.Label(root, textvariable=progress_label_var, anchor="se")
progress_label.pack(fill=tk.X, padx=20, pady=0)

progress_bar = ttk.Progressbar(root, variable=progress_bar_var, maximum=100)
progress_bar.pack(pady=0, padx=20, fill=tk.X)


# AI Rotate Photo Button
ai_rotate_frame = tk.Frame(root)
ai_rotate_frame.pack(padx=10, pady=10)

ai_rotate_button = tk.Button(ai_rotate_frame, text="AI based Photo Rotate", command=photos_ai_rotate, bg='#00bfff', fg='black', width=25,
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
ai_rotate_button.pack()


# Resize Photo Section
resize_strategy_frame = ttk.Frame(root, padding=5)
resize_strategy_frame.pack(padx=20, pady=0)

# Left label (explains the functionality)
resize_strategy_label = ttk.Label(resize_strategy_frame, text="Image Resizing Method", anchor="w")
resize_strategy_label.pack(side="left", padx=5)

# Create the radio buttons for 3 options
resize_strategy_crop_button = ttk.Radiobutton(
    resize_strategy_frame,
    text="Crop",
    variable=resize_strategy_var,
    value=RESIZE_STRATEGY_CROP
)
resize_strategy_crop_button.pack(side="left", padx=5)

resize_strategy_stretch_button = ttk.Radiobutton(
    resize_strategy_frame,
    text="Stretch",
    variable=resize_strategy_var,
    value=RESIZE_STRATEGY_STRETCH
)
resize_strategy_stretch_button.pack(side="left", padx=5)

resize_strategy_add_blank_sides_button = ttk.Radiobutton(
    resize_strategy_frame,
    text="Add Blank Sides",
    variable=resize_strategy_var,
    value=RESIZE_STRATEGY_BLANK_SIDES
)
resize_strategy_add_blank_sides_button.pack(side="left", padx=5)


# Frame to contain the labels and toggle button
is_fixed_size_frame = ttk.Frame(root, padding=0)
is_fixed_size_frame.pack(padx=20, pady=5)

is_fixed_size_left_label = ttk.Label(is_fixed_size_frame, text="Just Match the Aspect Ratio (OFF)", anchor="e")
is_fixed_size_left_label.pack(side="left", padx=5, pady=0)

# Toggle Button (using Checkbutton widget for simplicity)
is_fixed_size_toggle_button = ttk.Checkbutton(
    is_fixed_size_frame,
    variable=resize_is_fixed_size_var,
    onvalue=True,
    offvalue=False
)
is_fixed_size_toggle_button.pack(side="left", padx=5, pady=0)

is_fixed_size_right_label = ttk.Label(is_fixed_size_frame, text="Match Exact Size (ON)", anchor="w")
is_fixed_size_right_label.pack(side="left", padx=5, pady=0)


resize_frame = tk.Frame(root)
resize_frame.pack(padx=10, pady=5)

label = tk.Label(resize_frame, text="Enter Photos Size/Aspect Ratio:", bg='#f0f0f0')
label.pack(side=tk.LEFT)

resize_input = tk.Entry(resize_frame, textvariable=resize_aspect_ratio_var, width=20)
resize_input.pack(side=tk.LEFT, padx=(5, 10))

resize_button = tk.Button(resize_frame, text="Photos Resize", command=photos_resize, bg='#00bfff', fg='black',
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
resize_button.pack(side=tk.LEFT)


# Horizontal/Vertical Separation Button
horizontal_vertical_frame = tk.Frame(root)
horizontal_vertical_frame.pack(padx=10, pady=5)

horizontal_vertical_separate_button = tk.Button(horizontal_vertical_frame, text="Separate Horizontal & Vertical Photos", command=photos_horizontal_vertical_separate, bg='#00bfff', fg='black', width=40,
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
horizontal_vertical_separate_button.pack(pady=5)


# Bulk Photo Captured Date Change
captured_date_change_frame = tk.Frame(root)
captured_date_change_frame.pack(padx=10, pady=5)

label = tk.Label(captured_date_change_frame, text="Bulk Change Captured Date:", bg='#f0f0f0')
label.pack(side=tk.LEFT)

captured_date_change_input = tk.Entry(captured_date_change_frame, textvariable=captured_date_change_var, width=20)
captured_date_change_input.pack(side=tk.LEFT, padx=(5, 10))

captured_date_change_button = tk.Button(captured_date_change_frame, text="Captured Date Change", command=photos_captured_date_change, bg='#00bfff', fg='black',
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
captured_date_change_button.pack(side=tk.LEFT)

# Reduce Image Size Section (move to end)
reduce_size_frame = tk.Frame(root)
reduce_size_frame.pack(padx=10, pady=15)

reduce_size_label = tk.Label(reduce_size_frame, text="Enter Reduction Factor (0.1-1.0):", bg='#f0f0f0')
reduce_size_label.pack(side=tk.LEFT)

reduce_size_input = tk.Entry(reduce_size_frame, textvariable=reduce_size_factor_var, width=10)
reduce_size_input.pack(side=tk.LEFT, padx=(5, 10))

reduce_size_button = tk.Button(reduce_size_frame, text="Reduce Image Size", command=photos_reduce_size, bg='#00bfff', fg='black',
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
reduce_size_button.pack(side=tk.LEFT)

logger.info("App UI Loaded.")
root.mainloop()
logger.info("App Exited.")