# Go in ML Experiments

Исследовательский репозиторий для тестирования производительности Go в задачах Data Engineering и ML-инфраструктуры.

## Эксперименты
| № | Название | Описание |
|---|----------|----------|
| `01` | `csv-json-parallel` | Сравнение Go (goroutines) и Python (asyncio + ProcessPool) при CPU-bound парсинге CSV |
| `02` | `ml-api-stub` | HTTP-заглушка для ML-инференса (Go `net/http`) |

## 🚀 Быстрый старт (Эксперимент 01)
```bash
cd experiments/01-csv-json-parallel
make deps    # Установка Go/Python зависимостей
make bench   # Сборка, генерация данных, запуск сравнения
