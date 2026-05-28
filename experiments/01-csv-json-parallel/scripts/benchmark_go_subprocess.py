import subprocess
import time
import os
import json

BINARY_PATH = "./ml_processor"
OUTPUT_FILE = "output_go.json"

def run_go_binary():
    if not os.path.exists(BINARY_PATH):
        raise FileNotFoundError(
            f"Бинарник {BINARY_PATH} не найден.\n"
            "Сначала выполните: go build -o ml_processor processor.go"
        )

    # Замеряем только время выполнения процесса
    start = time.perf_counter()
    
    result = subprocess.run(
        [BINARY_PATH],
        capture_output=True,
        text=True,
        check=True
    )
    
    elapsed = time.perf_counter() - start
    return elapsed, result.stdout.strip()

if __name__ == "__main__":
    print("🟦 Тест: Python → subprocess → Go бинарник")
    try:
        elapsed, stdout = run_go_binary()
        print(f"⏱️ Время выполнения: {elapsed:.3f} сек")
        print(f"📤 Вывод Go: {stdout}")

        if os.path.exists(OUTPUT_FILE):
            with open(OUTPUT_FILE) as f:
                data = json.load(f)
            print(f"✅ Проверка: обработано {len(data)} строк")
        else:
            print("⚠️ Файл вывода не создан")
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка выполнения бинарника:\n{e.stderr}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")