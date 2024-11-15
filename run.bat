@echo off
REM Activate the Conda environment
call C:\Users\vatsa\miniconda3\Scripts\activate.bat bulk_image_editor

REM Change to the directory where app.py is located
cd /d C:\Users\vatsa\Documents\Shruti-Marriage-Photos-Helper

REM Run app.py in a new command prompt window (this won't block the batch script and it will run in background)
start /min python app.py

REM Close the batch script window immediately after starting the app (no need for further commands)
exit