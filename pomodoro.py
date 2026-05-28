import time
import sys
import os
import json
import datetime
from pathlib import Path

# --- カラーコード ---
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

WORK_MIN   = 25
SHORT_MIN  = 5
LONG_MIN   = 15
SESSIONS_BEFORE_LONG = 4

STATS_FILE = Path(__file__).parent / "stats.json"

def load_stats():
    if STATS_FILE.exists():
        return json.loads(STATS_FILE.read_text(encoding="utf-8"))
    return {"total_sessions": 0, "total_minutes": 0, "history": []}

def save_stats(stats):
    STATS_FILE.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()

def draw_bar(elapsed, total, width=40, color=GREEN):
    filled = int(width * elapsed / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * elapsed / total)
    return f"{color}{bar}{RESET} {pct:3d}%"

def format_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def beep(times=1):
    for _ in range(times):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(0.2)

def run_timer(label, minutes, color):
    total = minutes * 60
    print(f"\n  {BOLD}{color}{label}{RESET}")
    print(f"  {DIM}Ctrl+C で中断{RESET}\n")

    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            if elapsed >= total:
                elapsed = total
            remaining = total - elapsed
            bar = draw_bar(elapsed, total, color=color)
            line = f"  {bar}  残り {CYAN}{format_time(remaining)}{RESET} / {format_time(total)}"
            clear_line()
            sys.stdout.write(line)
            sys.stdout.flush()
            if elapsed >= total:
                break
            time.sleep(0.5)
    except KeyboardInterrupt:
        print(f"\n\n  {YELLOW}⚠ 中断しました{RESET}")
        return False

    print(f"\n\n  {BOLD}{color}✓ 完了！{RESET}")
    beep(2)
    return True

def show_stats():
    stats = load_stats()
    print(f"\n  {BOLD}{CYAN}=== 統計 ==={RESET}")
    print(f"  総セッション数 : {BOLD}{stats['total_sessions']}{RESET} ポモドーロ")
    print(f"  総作業時間     : {BOLD}{stats['total_minutes']}{RESET} 分")
    if stats["history"]:
        print(f"\n  {DIM}直近5セッション:{RESET}")
        for entry in stats["history"][-5:]:
            print(f"    {DIM}{entry['date']}  {entry['label']}{RESET}")
    print()

def main():
    # Windowsターミナルのカラー有効化
    if sys.platform == "win32":
        os.system("")

    session_count = 0

    print(f"\n  {BOLD}{RED}🍅 ポモドーロタイマー{RESET}")
    print(f"  {DIM}作業 {WORK_MIN}分 → 短休憩 {SHORT_MIN}分 → {SESSIONS_BEFORE_LONG}セット後に長休憩 {LONG_MIN}分{RESET}\n")

    stats = load_stats()

    while True:
        session_count += 1
        label = f"第 {session_count} セッション　作業中 🍅"
        print(f"  {DIM}{'─'*50}{RESET}")
        input(f"  {BOLD}Enter で開始（Ctrl+C で終了）{RESET} > ")

        ok = run_timer(label, WORK_MIN, RED)
        if not ok:
            break

        # 統計更新
        stats["total_sessions"] += 1
        stats["total_minutes"] += WORK_MIN
        stats["history"].append({
            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "label": f"セッション #{stats['total_sessions']}"
        })
        save_stats(stats)

        # 休憩の種別
        if session_count % SESSIONS_BEFORE_LONG == 0:
            break_label = f"長い休憩 ☕  ({LONG_MIN}分)"
            break_min   = LONG_MIN
            break_color = CYAN
        else:
            break_label = f"短い休憩 🌿  ({SHORT_MIN}分)"
            break_min   = SHORT_MIN
            break_color = GREEN

        show_stats()
        input(f"  {BOLD}Enter で休憩開始{RESET} > ")
        ok = run_timer(break_label, break_min, break_color)
        if not ok:
            break

    show_stats()
    print(f"  {DIM}お疲れ様でした！{RESET}\n")

if __name__ == "__main__":
    main()
