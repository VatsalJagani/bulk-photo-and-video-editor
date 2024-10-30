# Shruti-Marriage-Photos-Helper
Helper Python scripts to manage photos during the marriage to put on LED screen


#### Create Python Virtual Environment
* Create Virtual Environment
    ```
    python -m venv .venv
    ```
* Select the Python Interpreter in VS code (Ctrl+Shift+P)
* Run below command to activate the virtual environment in the terminal.
    * For bash script:
        ```
        source ./.venv/Scripts/activate
        ```
    * For Mac:
        ```
        source ./.venv/bin/activate
        ```
    * Via VS Code:
        * Select the Python interpreter as Python.exe file from the .venv/Scripts folder.

* Validate current Python path
    ```
    python -c "import os; print(os.environ['_'])"
    ```
    OR
    ```
    python -c "import os; print(os.environ['VIRTUAL_ENV'])"
    ```


#### Install Python dependencies
```
python -m pip install -r requirements.txt
```
