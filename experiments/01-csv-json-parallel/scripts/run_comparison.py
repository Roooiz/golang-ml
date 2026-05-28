import subprocess
import time
import os
import json
import sys
import psutil
import multiprocessing

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(SCRIPT_DIR, "..")
GO_BINARY = os.path.join(PROJECT_DIR, "bin", "processor")
GO_OUTPUT = os.path.join(PROJECT_DIR, "data", "output.json")
PY_OUTPUT = os.path.join(PROJECT_DIR, "data", "output_async.json")

def monitor_process(proc: subprocess.Popen, interval: float = 0.1):
    try:
        ps_proc = psutil.Process(proc.pid)
    except psutil.NoSuchProcess:
        return 0, 0, []
    
    ps_proc.cpu_percent(interval=None)  # Калибровка
    samples = []
    peak_mem_mb = 0

    while proc.poll() is None:
        try:
            mem_mb = ps_proc.memory_info().rss / 1024 / 1024
            peak_mem_mb = max(peak_mem_mb, mem_mb)
            cpu = ps_proc.cpu_percent(interval=None)  # Неблокирующий
            samples.append(cpu)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            break
        time.sleep(interval)

    avg_cpu = sum(samples) / len(samples) if samples else 0
    return peak_mem_mb, avg_cpu, samples

def run_with_monitoring(cmd: list, label: str):
    print(f"🔍 Запуск {label}...")
    start = time.perf_counter()
    
    # ⚠️ ВАЖНО: убираем stdout=subprocess.PIPE, чтобы прогресс-бары 
    # дочерних процессов выводились прямо в терминал
    proc = subprocess.Popen(
        cmd,
        cwd=PROJECT_DIR,
        start_new_session=True
    )
    
    peak_mem, avg_cpu, cpu_samples = monitor_process(proc, interval=0.1)
    proc.wait()
    elapsed = time.perf_counter() - start

    if proc.returncode != 0:
        raise RuntimeError(f"{label} завершился с ошибкой (exit {proc.returncode})")

    return {
        "time_sec": elapsed,
        "peak_mem_mb": peak_mem,
        "avg_cpu_percent": avg_cpu,
        "max_cpu_percent": max(cpu_samples) if cpu_samples else 0,
        "cpu_samples": cpu_samples,
        "rows": 0
    }

def count_rows(filepath: str) -> int:
    if not os.path.exists(filepath):
        return 0
    with open(filepath) as f:
        return len(json.load(f))

if __name__ == "__main__":
    input_csv = os.path.join(PROJECT_DIR, "data", "input.csv")
    if not os.path.exists(input_csv):
        print("❌ Сначала сгенерируйте данные: make data")
        exit(1)
    if not os.path.exists(GO_BINARY):
        print("❌ Сначала соберите бинарник: make build")
        exit(1)

    go_stats = run_with_monitoring(
        [GO_BINARY, "-input", "data/input.csv", "-output", "data/output.json"],
        "Go binary"
    )
    go_stats["rows"] = count_rows(GO_OUTPUT)

    py_stats = run_with_monitoring(
        [sys.executable, os.path.join(SCRIPT_DIR, "async_processor.py")],
        "Async Python"
    )
    py_stats["rows"] = count_rows(PY_OUTPUT)

    cores = multiprocessing.cpu_count()
    go_parallelism = go_stats["max_cpu_percent"] / 100
    py_parallelism = py_stats["max_cpu_percent"] / 100

    print("\n" + "="*70)
    print("📊 РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
    print("="*70)
    print(f"{'Метрика': <25} {'Go': >12} {'Python': >12}")
    print("-"*70)
    print(f"{'Строк обработано': <25} {go_stats['rows']: >12,} {py_stats['rows']: >12,}")
    print(f"{'⏱️ Время (сек)': <25} {go_stats['time_sec']: >12.3f} {py_stats['time_sec']: >12.3f}")
    print(f"{'🧠 Пик памяти (МБ)': <25} {go_stats['peak_mem_mb']: >12.1f} {py_stats['peak_mem_mb']: >12.1f}")
    print(f"{'⚡ Ср. CPU (% ядра)': <25} {go_stats['avg_cpu_percent']: >12.1f} {py_stats['avg_cpu_percent']: >12.1f}")
    print(f"{'🔥 Макс CPU (% ядра)': <25} {go_stats['max_cpu_percent']: >12.1f} {py_stats['max_cpu_percent']: >12.1f}")
    print(f"{'🧮 Ядер в пике (оценка)': <25} {go_parallelism: >12.1f} {py_parallelism: >12.1f}")
    print(f"{'(всего ядер в системе)': <25} {cores: >12}")
    print("="*70)
    
    speedup = py_stats["time_sec"] / go_stats["time_sec"] if go_stats["time_sec"] > 0 else 0
    mem_ratio = py_stats["peak_mem_mb"] / go_stats["peak_mem_mb"] if go_stats["peak_mem_mb"] > 0 else 0
    print(f"💡 Вывод: Go быстрее в {speedup:.2f}x, экономит память в {mem_ratio:.2f}x")
    print("="*70)
