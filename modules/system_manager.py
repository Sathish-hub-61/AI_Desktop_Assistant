import os
import platform
import subprocess
import ctypes

def open_application(app_name: str):
    """
    Open a common application by name.
    """
    app_name = app_name.lower().strip()
    apps = {
        "calculator": "calc.exe" if platform.system() == "Windows" else "gnome-calculator",
        "notepad": "notepad.exe" if platform.system() == "Windows" else "gedit",
        "browser": "start chrome" if platform.system() == "Windows" else "google-chrome",
        "explorer": "explorer.exe" if platform.system() == "Windows" else "nautilus",
    }
    if app_name in apps:
        try:
            if platform.system() == "Windows":
                os.startfile(apps[app_name])
            else:
                subprocess.run([apps[app_name]], check=True)
            return f"Opened {app_name}"
        except Exception as e:
            return f"Failed to open {app_name}: {e}"
    else:
        return f"Unknown application: {app_name}"

def system_command(command: str):
    """
    Execute system commands like shutdown, restart, sleep.
    """
    command = command.lower().strip()
    if command == "shutdown":
        if platform.system() == "Windows":
            os.system("shutdown /s /t 1")
            return "Shutting down..."
        else:
            subprocess.run(["shutdown", "now"])
            return "Shutting down..."
    elif command == "restart":
        if platform.system() == "Windows":
            os.system("shutdown /r /t 1")
            return "Restarting..."
        else:
            subprocess.run(["reboot"])
            return "Restarting..."
    elif command == "sleep":
        if platform.system() == "Windows":
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return "Going to sleep..."
        else:
            subprocess.run(["systemctl", "suspend"])
            return "Going to sleep..."
    else:
        return f"Unknown system command: {command}"

def volume_control(action: str):
    """
    Control volume: up, down, mute.
    """
    action = action.lower().strip()
    if platform.system() == "Windows":
        if action == "up":
            ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)  # VK_VOLUME_UP
            return "Volume up"
        elif action == "down":
            ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)  # VK_VOLUME_DOWN
            return "Volume down"
        elif action == "mute":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)  # VK_VOLUME_MUTE
            return "Volume muted"
        else:
            return "Unknown volume action"
    else:
        # For Linux/Mac, use amixer or similar
        return "Volume control not implemented for this OS"
