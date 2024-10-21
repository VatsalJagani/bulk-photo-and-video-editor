import tkinter as tk
from tkinter import filedialog

def drag_and_drop(event):
    folder_path = event.data
    folder_path = folder_path.replace(r'[', '').replace(r']', '')  # Remove brackets from Windows paths
    path_label.config(text=folder_path)

def run_function_1():
    # Replace this with your actual function 1 logic
    result = function_1(folder_path)
    result_label_1.config(text=result)

def run_function_2():
    # Replace this with your actual function 2 logic
    result = function_2(folder_path)
    result_label_2.config(text=result)

# Create the main window
window = tk.Tk()
window.title("Drag and Drop Folder UI")
window.geometry("400x200")

# Create a label to display the folder path
path_label = tk.Label(window, text="Drop a folder here")
path_label.pack()

# Create buttons for the two functions
button_1 = tk.Button(window, text="Run Function 1", command=run_function_1)
button_1.pack()

button_2 = tk.Button(window, text="Run Function 2", command=run_function_2)
button_2.pack()

# Create labels to display the results
result_label_1 = tk.Label(window, text="")
result_label_1.pack()

result_label_2 = tk.Label(window, text="")
result_label_2.pack()

# Bind the drag and drop event to the window
window.bind("<Drop>", drag_and_drop)
window.bind("<DragEnter>", lambda e: e.widget.focus_force())

window.mainloop()
