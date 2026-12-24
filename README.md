# README

## System Requirements

- **Operating System:** Windows 7 SP1 or newer.
- **Python:** Python 3.8.10.
- **Input Devices:** Keyboard and mouse.
- **Output Devices:** Monitor.
- **pip:** Python package manager (included with Python installation).

## Installation and Execution

### 1. Install Python

Download Python 3.8.10 from the official Python website:

https://www.python.org/downloads/release/python-3810/

During installation, make sure to enable **Add Python to PATH**.

Verify the installation:

```cmd
python --version
pip --version
```
or 
```
py --version
pip --version
```

### 2. Create a Virtual Environment in Project Folder

Navigate to the project directory and create a virtual environment:

```cmd
python -m venv <environment_name>
```

### 3. Activate the Virtual Environment

```cmd
<environment_name>\Scripts\activate
```

### 4. Install Dependencies

Install all required packages:

```cmd
pip install -r requirements.txt
```

### 5. Run the Application

```cmd
py main.py
```

---

## Building for Windows

The application can be packaged into a standalone executable using **PyInstaller**.

### 1. Activate the Virtual Environment

```cmd
<environment_name>\Scripts\activate
```

### 2. Install PyInstaller

```cmd
pip install pyinstaller
```

### 3. Build the Executable

```cmd
pyinstaller --onefile --noconsole main.py
```

### 4. Locate the Executable

After the build completes, the executable will be available in the `dist` directory:

```text
project/
├── build/
├── dist/
│   └── main.exe
├── venv/
├── main.py
├── requirements.txt
└── README.md
```

The generated `main.exe` can be distributed as a standalone application.
