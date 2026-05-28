import csv
import random
import os

NUM_ROWS = 1_000_000
NUM_FEATURES = 10
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(SCRIPT_DIR, "..")
OUTPUT_FILE = os.path.join(PROJECT_DIR, "data", "input.csv")

def main():
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    print(f"⏳ Генерация {NUM_ROWS:,} строк...")
    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id"] + [f"f{i}" for i in range(NUM_FEATURES)])
        for i in range(1, NUM_ROWS + 1):
            row = [i] + [round(random.uniform(-10.0, 10.0), 4) for _ in range(NUM_FEATURES)]
            writer.writerow(row)
    print("✅ data/input.csv готов")

if __name__ == "__main__":
    main()
