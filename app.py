import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES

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
resize_aspect_ratio_var = tk.StringVar()  # Aspect ratio / width-height input


def drag_and_drop(event):
    folder_path.set(event.data)
    print(f"folder path - {event.data}")


# Photos bulk change options
def photos_resize():
    info_msg.set(f"Resizing photos - {folder_path.get()}")

def photos_ai_rotate():
    info_msg.set(f"Rotating photos - {folder_path.get()}")

def photos_horizontal_vertical_separate():
    info_msg.set(f"Separating horizontal and vertical photos - {folder_path.get()}")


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


# AI Rotate Photo Button
ai_rotate_frame = tk.Frame(root)
ai_rotate_frame.pack(padx=10, pady=5)

ai_rotate_button = tk.Button(ai_rotate_frame, text="AI based Photo Rotate", command=photos_ai_rotate, bg='#00bfff', fg='black', width=25,
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
ai_rotate_button.pack()

# Resize Photo Section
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
horizontal_vertical_separate_button.pack()



logger.info("App UI Loaded.")
root.mainloop()
logger.info("App Exited.")