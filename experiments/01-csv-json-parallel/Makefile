BINARY := bin/processor
PY_REQ := requirements.txt

.PHONY: deps build data bench clean

deps:
	@go mod download 2>/dev/null || true
	@test -d venv || python3 -m venv venv
	@venv/bin/pip install -q --upgrade pip 2>/dev/null
	@venv/bin/pip install -q -r $(PY_REQ) 2>/dev/null || true

build: deps
	@mkdir -p bin
	go build -ldflags="-s -w" -o $(BINARY) cmd/processor/main.go

data: deps
	@mkdir -p data
	venv/bin/python scripts/generate_csv.py

bench: deps build data
	@echo "🚀 Запуск сравнительного бенчмарка..."
	venv/bin/python scripts/run_comparison.py

clean:
	rm -rf bin/ venv/ data/input.csv data/output*.json
	go clean
