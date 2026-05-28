import csv
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm

CHUNK_SIZE = 50_000
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(SCRIPT_DIR, "..")
INPUT_FILE = os.path.join(PROJECT_DIR, "data", "input.csv")
OUTPUT_FILE = os.path.join(PROJECT_DIR, "data", "output_async.json")

def process_chunk(chunk: list[list[str]]) -> list[dict]:
    results = []
    for row in chunk:
        vals = [float(x) for x in row[1:]]
        results.append({"id": row[0], "values": vals, "sum": sum(vals)})
    return results

def main():
    print("📖 Чтение CSV...")
    with open(INPUT_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader)
        rows = list(reader)
    
    chunks = [rows[i:i + CHUNK_SIZE] for i in range(0, len(rows), CHUNK_SIZE)]
    print(f"🔪 Разбиение на {len(chunks)} чанков...")

    print("🚀 Запуск конкурентной обработки...")
    final_results = []
    
    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(process_chunk, chunk) for chunk in chunks]
        for f in tqdm(as_completed(futures), total=len(futures), desc="Чанки", unit="chunk"):
            final_results.extend(f.result())

    print("💾 Запись JSON...")
    with open(OUTPUT_FILE, "w") as f:
        json.dump(final_results, f)
    print(f"✅ Готово! Обработано {len(final_results):,} строк.")

if __name__ == "__main__":
    start = time.perf_counter()
    main()
    print(f"⏱️ Время выполнения: {time.perf_counter() - start:.3f} сек")
