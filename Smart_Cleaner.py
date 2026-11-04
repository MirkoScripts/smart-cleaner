import os
import shutil
import sys
import msvcrt

USER_PROFILE = os.environ['USERPROFILE']
# Skeniramo ceo C: disk
ROOT_DRIVE = "C:\\"

try:
    SCRIPT_PATH = os.path.abspath(__file__)
except NameError:
    SCRIPT_PATH = ""

OPTIONS = [
    {"text": "Delete folder Documents", "path": os.path.join(USER_PROFILE, "Documents")},
    {"text": "Delete downloaded files", "path": os.path.join(USER_PROFILE, "Downloads")},
    {"text": "Clear photos", "path": os.path.join(USER_PROFILE, "Pictures")},
    {"text": "Scan Whole Disk (Folders only, Exclude Apps/Shortcuts)", "path": "SCAN_DISK"}
]

cached_sizes = {}
last_top_10 = []

def quick_folder_size(folder_path):
    """Brzo računa veličinu foldera ignorišući aplikacije i prečice."""
    if not os.path.exists(folder_path):
        return 0.0
    total_size = 0
    try:
        for root, dirs, files in os.walk(folder_path):
            # Preskačemo Windows i sistemske foldere da skripta ne bi usporila ili zabola
            if any(p in root for p in ["C:\\Windows", "$Recycle.Bin", "System Volume Information"]):
                continue
            for file in files:
                # Potpuno ignorišemo prečice i aplikacije/instalacije
                if file.lower().endswith(('.lnk', '.url', '.exe', '.msi', '.bat', '.cmd')):
                    continue
                try:
                    total_size += os.path.getsize(os.path.join(root, file))
                except:
                    continue
    except Exception:
        pass
    return total_size / (1024 * 1024)

def update_menu_sizes():
    global cached_sizes
    for option in OPTIONS:
        path = option["path"]
        if path != "SCAN_DISK":
            cached_sizes[path] = quick_folder_size(path)

def scan_whole_disk_smart():
    """Skenira ceo disk i desktop, gleda isključivo foldere, ignoriše .exe i prečice."""
    global last_top_10
    sys.stdout.write("\x1b[H\x1b[J")
    print("=== SCANNING WHOLE DISK C: (Folders Only) ===\n")
    print("Filtering out shortcuts (.lnk) and applications (.exe)...\n")
    
    folder_weights = {}
    
    # Prvo skeniramo podfoldere na samom Desktopu korisnika
    desktop_path = os.path.join(USER_PROFILE, "Desktop")
    if os.path.exists(desktop_path):
        print("Checking Desktop folders...")
        try:
            for item in os.listdir(desktop_path):
                item_path = os.path.join(desktop_path, item)
                if os.path.isdir(item_path):
                    size = quick_folder_size(item_path)
                    if size > 0:
                        folder_weights[item_path] = size * 1024 * 1024
        except:
            pass

    # Skeniramo glavne korisničke i programske lokacije na C: disku
    main_paths = [
        os.path.join(USER_PROFILE, "Documents"),
        os.path.join(USER_PROFILE, "Downloads"),
        os.path.join(USER_PROFILE, "Pictures"),
        os.path.join(USER_PROFILE, "Videos"),
        os.path.join(USER_PROFILE, "AppData", "Local"),
        os.path.join(USER_PROFILE, "AppData", "Roaming"),
        r"C:\ProgramData"
    ]
    
    for target in main_paths:
        if not os.path.exists(target):
            continue
        print(f"Checking: {target}...")
        try:
            # Gledamo foldere na prvom nivou ovih velikih lokacija
            for entry in os.scandir(target):
                if entry.is_dir(follow_symlinks=False):
                    size = quick_folder_size(entry.path)
                    if size > 10:  # Beležimo samo foldere veće od 10 MB radi brzine i preglednosti
                        folder_weights[entry.path] = size * 1024 * 1024
        except:
            continue

    # Sortiramo i izvlačimo top 10 najvećih čistih foldera
    sorted_folders = sorted(folder_weights.items(), key=lambda x: x[1], reverse=True)[:10]
    last_top_10 = sorted_folders
    
    sys.stdout.write("\x1b[H\x1b[J")
    print("=== TOP 10 LARGEST FOLDERS (Clean Data Only) ===")
    if not sorted_folders:
        print("No heavy data folders detected.")
    else:
        for idx, (folder, size) in enumerate(sorted_folders):
            size_mb = size / (1024 * 1024)
            if size_mb > 1024:
                print(f"[{idx+1}] {folder} -> \x1b[1;31m{size_mb/1024:.2f} GB\x1b[0m")
            else:
                print(f"[{idx+1}] {folder} -> \x1b[1;33m{size_mb:.2f} MB\x1b[0m")
                
    print("\n" + "="*40)
    print("To delete a folder, type its number (1-10) and press Enter.")
    print("Or just press ENTER to go back to main menu.")

def delete_folder_contents(folder_path):
    if not os.path.exists(folder_path):
        print(f"\n[INFO] Folder does not exist: {folder_path}")
        return

    files_deleted = 0
    folders_deleted = 0

    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if SCRIPT_PATH and os.path.abspath(item_path) == SCRIPT_PATH:
            continue

        try:
            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
                folders_deleted += 1
            else:
                os.remove(item_path)
                files_deleted += 1
        except Exception:
            continue

    print(f"\n[SUCCESS] Cleaned! Removed {files_deleted} files and {folders_deleted} folders.")
    if folder_path in cached_sizes:
        cached_sizes[folder_path] = 0.0

def display_menu(selected_index):
    sys.stdout.write("\x1b[H\x1b[J")
    print("=== TURBO CLEANER & DISK ANALYZER ===")
    print("Controls: 'W' (UP), 'S' (DOWN), 'ENTER' (Select), 'ESC' (Exit)\n")
    
    for i, option in enumerate(OPTIONS):
        path = option["path"]
        if path == "SCAN_DISK":
            display_text = option["text"]
        else:
            size = cached_sizes.get(path, 0.0)
            display_text = f"{option['text']} (~{size:.2f} MB)"
            
        if i == selected_index:
            print(f" > \x1b[1;36m[{i+1}] {display_text}\x1b[0m")
        else:
            print(f"   [{i+1}] {display_text}")
    print("\n" + "="*40)
    sys.stdout.flush()

def main():
    os.system("") 
    print("Initializing components...")
    update_menu_sizes()
    selected_index = 0
    
    while True:
        display_menu(selected_index)
        char = msvcrt.getch()
        
        if char in (b'\x00', b'\xe0'):
            msvcrt.getch() 
            continue
            
        try:
            key = char.decode('utf-8').lower()
        except UnicodeDecodeError:
            key = ""

        if key == 'w':
            selected_index = (selected_index - 1) % len(OPTIONS)
        elif key == 's':
            selected_index = (selected_index + 1) % len(OPTIONS)
            
        elif char == b'\r':  # ENTER
            chosen_option = OPTIONS[selected_index]
            
            if chosen_option["path"] == "SCAN_DISK":
                scan_whole_disk_smart()
                action = input("\nEnter number to delete (or leave blank to go back): ")
                if action.isdigit():
                    num = int(action)
                    if 1 <= num <= len(last_top_10):
                        target_to_delete = last_top_10[num-1][0]
                        print(f"\nTarget folder: {target_to_delete}")
                        confirm = input("do you want to delete these cache files the clear will free you (yes/no): ")
                        if confirm.lower() in ['yes', 'y']:
                            delete_folder_contents(target_to_delete)
                        else:
                            print("[INFO] Canceled.")
                    else:
                        print("[ERROR] Invalid number.")
                    print("\nPress any key...")
                    msvcrt.getch()
            else:
                print(f"\nTarget folder: {chosen_option['path']}")
                user_choice = input("do you want to delete these cache files the clear will free you (yes/no): ")
                if user_choice.lower() in ['yes', 'y']:
                    delete_folder_contents(chosen_option["path"])
                else:
                    print("[INFO] Action canceled.")
                print("\nPress any key to return to menu...")
                msvcrt.getch()
            
            update_menu_sizes()
            
        elif char == b'\x1b':  # ESC
            print("\nExiting program...")
            break

if __name__ == "__main__":
    main()
