import os
import shutil
import sys
import msvcrt
import time
import threading

USER_PROFILE = os.environ.get('USERPROFILE', os.path.expanduser('~'))

try:
    SCRIPT_PATH = os.path.abspath(__file__)
except NameError:
    SCRIPT_PATH = ""

# ---------- ANSI ----------
RESET   = "\x1b[0m"
BOLD    = "\x1b[1m"
DIM     = "\x1b[2m"
CYAN    = "\x1b[1;36m"
MAGENTA = "\x1b[1;35m"
GREEN   = "\x1b[1;32m"
YELLOW  = "\x1b[1;33m"
RED     = "\x1b[1;31m"
WHITE   = "\x1b[1;37m"

SPINNER = "◐◓◑◒"
SKIP_NAMES = {"$Recycle.Bin", "System Volume Information"}

OPTIONS = [
    {"text": "Delete folder Documents", "path": os.path.join(USER_PROFILE, "Documents")},
    {"text": "Delete downloaded files", "path": os.path.join(USER_PROFILE, "Downloads")},
    {"text": "Clear photos",            "path": os.path.join(USER_PROFILE, "Pictures")},
    {"text": "Scan Whole Disk (find largest folders)", "path": "SCAN_DISK"},
]

cached_sizes = {}
last_scan = []

# ---------- helpers ----------
def fmt_size(b):
    if b < 1024:
        return f"{int(b)} B"
    for unit in ("KB", "MB", "GB", "TB"):
        b /= 1024.0
        if b < 1024 or unit == "TB":
            return f"{b:.2f} {unit}"

def make_bar(done, total, width=34, color=GREEN):
    if total <= 0:
        pct = 1.0
    else:
        pct = min(1.0, max(0.0, done / total))
    filled = int(pct * width)
    bar = f"{color}{'█' * filled}{RESET}{DIM}{'░' * (width - filled)}{RESET}"
    return f"{bar} {WHITE}{pct * 100:5.1f}%{RESET}"

def render(lines):
    sys.stdout.write("\x1b[?25l\x1b[H" + "\n".join(lines) + "\x1b[J")
    sys.stdout.flush()

def clear():
    sys.stdout.write("\x1b[H\x1b[J")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\x1b[?25h")
    sys.stdout.flush()

def wait_key(msg="  Press any key to return to menu..."):
    sys.stdout.write(f"\n{msg}")
    sys.stdout.flush()
    show_cursor()
    msvcrt.getch()

# ---------- fast scan (no file-type skipping) ----------
def scan_one(root, st):
    """Recursively measure a folder with os.scandir (very fast on Windows)."""
    size = 0
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            if e.name in SKIP_NAMES:
                                continue
                            st["folders"] += 1
                            stack.append(e.path)
                        else:
                            sz = e.stat(follow_symlinks=False).st_size
                            size += sz
                            st["files"] += 1
                            st["bytes"] += sz
                    except OSError:
                        st["failed"] += 1
        except OSError:
            continue
    return size

def fast_folder_size(path):
    if not os.path.exists(path):
        return 0.0
    dummy = {"folders": 0, "files": 0, "failed": 0, "bytes": 0}
    return scan_one(path, dummy) / (1024 * 1024)

def update_menu_sizes_with_progress():
    clear()
    sys.stdout.write(f"\n  {CYAN}Scanning your folders...{RESET}\n\n")
    sys.stdout.flush()
    for opt in OPTIONS:
        p = opt["path"]
        if p == "SCAN_DISK":
            continue
        sys.stdout.write(f"    {DIM}{opt['text']} ...{RESET}")
        sys.stdout.flush()
        cached_sizes[p] = fast_folder_size(p)
        sys.stdout.write(
            f"\r    {GREEN}✓{RESET} {opt['text']} "
            f"{DIM}(~{cached_sizes[p]:.2f} MB){RESET}\n"
        )
        sys.stdout.flush()
    time.sleep(0.2)
    clear()

# ---------- target collection for whole-disk scan ----------
def collect_targets():
    roots = [
        os.path.join(USER_PROFILE, "Desktop"),
        os.path.join(USER_PROFILE, "Documents"),
        os.path.join(USER_PROFILE, "Downloads"),
        os.path.join(USER_PROFILE, "Pictures"),
        os.path.join(USER_PROFILE, "Videos"),
        os.path.join(USER_PROFILE, "AppData", "Local"),
        os.path.join(USER_PROFILE, "AppData", "Roaming"),
        r"C:\ProgramData",
    ]
    targets = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        try:
            with os.scandir(root) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False) and e.name not in SKIP_NAMES:
                            targets.append(e.path)
                    except OSError:
                        continue
        except OSError:
            continue
    return targets

# ---------- live renderers ----------
def render_scan(state, spin):
    cur = state.get("current", "")
    if len(cur) > 62:
        cur = "..." + cur[-59:]
    lines = [
        "",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        f"  {CYAN}   SCANNING DISK{RESET}",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        "",
        f"   {spin}  {make_bar(state['bar_done'], state['bar_total'], 34, CYAN)}"
        f"   {DIM}({state['bar_done']}/{state['bar_total']} folders){RESET}",
        f"   {DIM}Current:{RESET} {WHITE}{cur}{RESET}",
        "",
        f"   Files: {GREEN}{state['files']:,}{RESET}    "
        f"Folders: {GREEN}{state['folders']:,}{RESET}    "
        f"Size: {YELLOW}{fmt_size(state['bytes'])}{RESET}",
    ]
    if state.get("failed"):
        lines.append(f"   {YELLOW}Inaccessible entries: {state['failed']}{RESET}")
    render(lines)

def render_delete(state, spin):
    cur = state.get("current", "")
    if len(cur) > 62:
        cur = "..." + cur[-59:]
    lines = [
        "",
        f"  {RED}════════════════════════════════════════════════════════════════{RESET}",
        f"  {RED}   CLEANING{RESET}",
        f"  {RED}════════════════════════════════════════════════════════════════{RESET}",
        "",
        f"   {spin}  {make_bar(state['bar_done'], state['bar_total'], 34, RED)}",
        f"   {DIM}Deleting:{RESET} {WHITE}{cur}{RESET}",
        "",
        f"   Files: {GREEN}{state['del_files']:,}{RESET}    "
        f"Folders: {GREEN}{state['del_folders']:,}{RESET}",
    ]
    if state.get("failed"):
        lines.append(f"   {YELLOW}Skipped (locked/denied): {state['failed']}{RESET}")
    render(lines)

def animate(worker, state, render_fn):
    t = threading.Thread(target=worker, args=(state,), daemon=True)
    t.start()
    render_fn(state, SPINNER[0])
    i = 0
    while t.is_alive():
        i += 1
        render_fn(state, SPINNER[i % len(SPINNER)])
        time.sleep(0.07)
    t.join()
    render_fn(state, f"{GREEN}✓{RESET}")

# ---------- multi-select parsing ----------
def parse_indices(raw, max_n):
    raw = raw.replace(" ", "").replace(";", ",")
    if not raw:
        return []
    result, seen = [], set()
    for part in raw.split(","):
        if not part:
            continue
        if "-" in part:
            try:
                a, b = part.split("-", 1)
                a, b = int(a), int(b)
                if a > b:
                    a, b = b, a
                for i in range(a, b + 1):
                    if 1 <= i <= max_n and i not in seen:
                        seen.add(i)
                        result.append(i)
            except ValueError:
                continue
        elif part.isdigit():
            i = int(part)
            if 1 <= i <= max_n and i not in seen:
                seen.add(i)
                result.append(i)
    return result

# ---------- results view ----------
def show_scan_results(items):
    lines = [
        "",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        f"  {MAGENTA}   TOP 10 LARGEST FOLDERS{RESET}",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        "",
    ]
    if not items:
        lines.append(f"   {DIM}No folders larger than 10 MB found.{RESET}")
    else:
        for i, (path, size) in enumerate(items, 1):
            color = RED if size > 1024 ** 3 else YELLOW
            disp = path if len(path) <= 58 else "..." + path[-55:]
            lines.append(
                f"   {DIM}[{i:>2}]{RESET}  {color}{fmt_size(size):>10}{RESET}  "
                f"{WHITE}{disp}{RESET}"
            )
    render(lines)

# ---------- deletion ----------
def count_tree(root):
    files = folders = 0
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            folders += 1
                            stack.append(e.path)
                        else:
                            files += 1
                    except OSError:
                        files += 1
        except OSError:
            continue
    return files, folders

def delete_multiple(folders):
    plan = []
    for folder in folders:
        if not os.path.exists(folder):
            continue
        try:
            names = os.listdir(folder)
        except OSError:
            continue
        for name in names:
            ip = os.path.join(folder, name)
            if SCRIPT_PATH and os.path.abspath(ip) == SCRIPT_PATH:
                continue
            try:
                if os.path.isdir(ip) and not os.path.islink(ip):
                    f, d = count_tree(ip)
                    plan.append((ip, True, f, d))
                else:
                    plan.append((ip, False, 0, 0))
            except OSError:
                continue

    if not plan:
        clear()
        print(f"\n  {DIM}Nothing to delete (folder is empty or missing).{RESET}")
        return

    total = sum((1 + d + f) if is_dir else 1 for _, is_dir, f, d in plan)
    state = {
        "bar_done": 0, "bar_total": total,
        "del_files": 0, "del_folders": 0, "failed": 0,
        "current": "",
    }

    def worker(st):
        for ip, is_dir, f, d in plan:
            st["current"] = ip
            try:
                if is_dir:
                    shutil.rmtree(ip)
                    st["del_folders"] += d + 1
                    st["del_files"] += f
                else:
                    os.remove(ip)
                    st["del_files"] += 1
            except OSError:
                st["failed"] += 1
            st["bar_done"] = st["del_files"] + st["del_folders"]

    animate(worker, state, render_delete)

    clear()
    print()
    print(f"  {GREEN}✓ Cleanup complete!{RESET}")
    print(f"    Files removed:   {GREEN}{state['del_files']:,}{RESET}")
    print(f"    Folders removed: {GREEN}{state['del_folders']:,}{RESET}")
    if state["failed"]:
        print(f"    {YELLOW}Skipped (locked/denied): {state['failed']}{RESET}")

    for folder in folders:
        if folder in cached_sizes:
            cached_sizes[folder] = 0.0

# ---------- menu / actions ----------
def display_menu(selected):
    lines = [
        "",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        f"  {MAGENTA}   ▸ SMART CLEANER v2.0{RESET}  {DIM}— Turbo Disk Analyzer{RESET}",
        f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}",
        "",
        f"  {DIM}Controls:  W / S = navigate    ENTER = select    ESC = exit{RESET}",
        "",
    ]
    for i, opt in enumerate(OPTIONS):
        p = opt["path"]
        if p == "SCAN_DISK":
            text, size_part = opt["text"], ""
        else:
            text = opt["text"]
            size_part = f"  {DIM}(~{cached_sizes.get(p, 0.0):.2f} MB){RESET}"
        if i == selected:
            lines.append(f"   {CYAN}▶{RESET} {BOLD}[{i + 1}]{RESET} {CYAN}{text}{RESET}{size_part}")
        else:
            lines.append(f"     {DIM}[{i + 1}]{RESET} {text}{size_part}")
    lines.append("")
    lines.append(f"  {CYAN}════════════════════════════════════════════════════════════════{RESET}")
    render(lines)

def handle_disk_scan():
    global last_scan
    targets = collect_targets()
    if not targets:
        clear()
        print(f"\n  {YELLOW}No folders to scan.{RESET}")
        wait_key()
        return

    state = {
        "bar_done": 0, "bar_total": len(targets),
        "files": 0, "folders": 0, "bytes": 0, "failed": 0,
        "current": "", "results": None,
    }

    def worker(st):
        results = {}
        total = len(targets)
        for i, tgt in enumerate(targets):
            st["current"] = tgt
            results[tgt] = scan_one(tgt, st)
            st["bar_done"] = i + 1
        st["results"] = results

    animate(worker, state, render_scan)

    results = state["results"] or {}
    items = sorted(results.items(), key=lambda x: x[1], reverse=True)
    items = [(p, s) for p, s in items if s > 10 * 1024 * 1024][:10]
    last_scan = items

    show_scan_results(items)
    show_cursor()

    sys.stdout.write(
        f"\n  {WHITE}Enter number(s) to delete{RESET} "
        f"{DIM}(e.g. 1,2,5 or 1-3){RESET}, blank to cancel: "
    )
    sys.stdout.flush()
    indices = parse_indices(input().strip(), len(items))
    if not indices:
        return
    chosen = [items[i - 1][0] for i in indices]

    clear()
    print(f"\n  {MAGENTA}Selected for deletion:{RESET}\n")
    for f in chosen:
        print(f"    {RED}✗{RESET} {f}")
    print()
    print(f"  {YELLOW}This permanently deletes ALL contents of these folders.{RESET}")
    sys.stdout.write(f"  Confirm? (yes/no): ")
    sys.stdout.flush()
    if input().strip().lower() not in ("yes", "y"):
        print(f"\n  {DIM}[INFO] Canceled.{RESET}")
        wait_key()
        return

    delete_multiple(chosen)
    wait_key()

def handle_fixed_delete(path):
    clear()
    print()
    print(f"  {CYAN}Target folder:{RESET} {WHITE}{path}{RESET}")
    print(f"  {CYAN}Current size:{RESET}  {YELLOW}~{cached_sizes.get(path, 0.0):.2f} MB{RESET}")
    print()
    if not os.path.exists(path):
        print(f"  {DIM}[INFO] Folder does not exist.{RESET}")
        wait_key()
        return
    print(f"  {YELLOW}This will permanently delete ALL contents of this folder.{RESET}")
    sys.stdout.write(f"  Confirm? (yes/no): ")
    sys.stdout.flush()
    if input().strip().lower() not in ("yes", "y"):
        print(f"\n  {DIM}[INFO] Canceled.{RESET}")
        wait_key()
        return
    delete_multiple([path])
    wait_key()

def handle_selection(index):
    opt = OPTIONS[index]
    if opt["path"] == "SCAN_DISK":
        handle_disk_scan()
    else:
        handle_fixed_delete(opt["path"])

# ---------- banner & main ----------
def show_banner():
    clear()
    print()
    print()
    title = "SMART CLEANER v2.0"
    sub   = "Turbo Disk Analyzer & Cleaner"
    for ch in title:
        sys.stdout.write(f"{MAGENTA}{ch}{RESET}")
        sys.stdout.flush()
        time.sleep(0.025)
    print()
    time.sleep(0.15)
    for ch in sub:
        sys.stdout.write(f"{DIM}{ch}{RESET}")
        sys.stdout.flush()
        time.sleep(0.008)
    print()
    time.sleep(0.35)

def main():
    os.system("")
    show_banner()
    update_menu_sizes_with_progress()

    selected = 0
    while True:
        display_menu(selected)
        show_cursor()
        char = msvcrt.getch()

        if char in (b'\x00', b'\xe0'):
            msvcrt.getch()
            continue

        try:
            key = char.decode('utf-8').lower()
        except UnicodeDecodeError:
            key = ""

        if key == 'w':
            selected = (selected - 1) % len(OPTIONS)
        elif key == 's':
            selected = (selected + 1) % len(OPTIONS)
        elif char == b'\r':
            handle_selection(selected)
        elif char == b'\x1b':
            clear()
            print(f"\n  {CYAN}Goodbye!{RESET}\n")
            show_cursor()
            return

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        show_cursor()
        print("\n  Interrupted.")
    finally:
        show_cursor()
