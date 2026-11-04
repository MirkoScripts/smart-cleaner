# Smart Cleaner

Smart Cleaner is a local console utility designed to scan your disk storage, identify heavy data directories, and perform targeted cleaning operations. It helps free up disk space by clearing specific user directories such as Documents, Downloads, and Pictures (Photos) while dynamically filtering out applications and shortcuts.

## Features

- **Ultra-Fast Disk Scanning**: Recursively scans the primary C: drive and maps out the top 10 largest folders.
- **Smart Data Filtering**: Completely ignores shortcuts (.lnk, .url) and executable files (.exe, .msi, .bat, .cmd) on the Desktop and disk structures during analysis to focus solely on user data.
- **Self-Preservation Protocol**: Automatically detects its own location to prevent accidental deletion if executed inside targeted cleanup areas like the Downloads folder.
- **Safe Directory Operations**: Safely removes uncompressed assets and subfolders while bypassing locked system files or items currently in active use.
- **Interactive Keyboard Interface**: Uses direct terminal input (W and S keys) for smooth navigation without terminal flickering or display lagging.

## Requirements

- Windows 10 or Windows 11 operating system
- Python 3.x environment installed

## How to Use

1. Save the script on your system as `Smart_cleaner.py`.
2. Open Command Prompt (CMD) as an Administrator.
3. Navigate to the folder where the file is located using the change directory command:
   ```bash
   cd C:\Users\Name\Downloads
   ```
   (replace name with your user name)
4. Execute the program by entering the following command:
   ```bash
   python Smart_cleaner.py
   ```
5. Use the navigation keys to control the menu:
   - Press W to move the selection pointer Up.
   - Press S to move the selection pointer Down.
   - Press Enter to select a folder cleanup profile or trigger the full disk scanner.
   - Press ESC at any point to close the application immediately.
6. When selecting a deletion target or choosing a ranked folder from the disk scanner results, type your selection or confirm the explicit prompt to execute the clean-up routine.
