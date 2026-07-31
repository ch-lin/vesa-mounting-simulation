# VESA Mounting Simulation

This is an interactive Python program for simulating VESA mounts.

## Environment Setup

To avoid affecting your system's Python environment, it is highly recommended to use a Virtual Environment to run this project. Follow these steps for the initial setup:

### 1. Create a Virtual Environment
In the project root directory, open your terminal and run the following command to create a virtual environment named `venv`:
```bash
python3 -m venv venv
```

### 2. Activate the Virtual Environment
Once created, you need to activate it (this step is required every time you open a new terminal to run the program):
```bash
source venv/bin/activate
```
*(After successful activation, you should see `(venv)` at the beginning of your terminal prompt)*

### 3. Install Dependencies
With the virtual environment activated, install the required packages (like matplotlib, numpy, etc.) listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

## Running the Program

After setting up the environment and activating the virtual environment, you can run the program using:

```bash
python interactive_arm.py
```

## FAQ

**Q: Why is `venv` added to `.gitignore`?**
A: The `venv` directory contains the Python executable and installed packages that are bound to your specific operating system. These files are not only very large but also cannot be run directly on other computers (or different operating systems). The standard practice is to exclude `venv` from Git and instead use `requirements.txt` so everyone can build their own clean virtual environment and install the required packages on their local machine.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
