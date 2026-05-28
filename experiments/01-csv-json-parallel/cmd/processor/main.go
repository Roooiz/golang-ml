package main

import (
	"encoding/csv"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"os"
	"strconv"
	"sync"
	"sync/atomic"
	"time"
)

type Row struct {
	ID     string    `json:"id"`
	Values []float64 `json:"values"`
	Sum    float64   `json:"sum"`
}

func processBatch(rows []Row) {
	for i := range rows {
		var sum float64
		for _, v := range rows[i].Values {
			sum += v
		}
		rows[i].Sum = sum
	}
}

func main() {
	inputPath := flag.String("input", "data/input.csv", "Path to input CSV")
	outputPath := flag.String("output", "data/output.json", "Path to output JSON")
	batchSize := flag.Int("batch", 1000, "Rows per goroutine")
	flag.Parse()

	f, err := os.Open(*inputPath)
	if err != nil {
		log.Fatalf("❌ Не удалось открыть %s: %v", *inputPath, err)
	}
	defer f.Close()

	reader := csv.NewReader(f)
	if _, err := reader.Read(); err != nil {
		log.Fatal("❌ CSV пустой или нет заголовка")
	}

	var all []Row
	for {
		rec, err := reader.Read()
		if err == io.EOF {
			break
		}
		if err != nil || len(rec) < 2 {
			continue
		}

		vals := make([]float64, 0, len(rec)-1)
		for _, v := range rec[1:] {
			fv, err := strconv.ParseFloat(v, 64)
			if err != nil {
				continue
			}
			vals = append(vals, fv)
		}
		all = append(all, Row{ID: rec[0], Values: vals})
	}

	total := int64(len(all))
	if total == 0 {
		log.Fatal("❌ Не удалось распарсить ни одной строки")
	}

	var processed atomic.Int64
	var wg sync.WaitGroup
	done := make(chan struct{})

	// Прогресс-бар
	go func() {
		ticker := time.NewTicker(500 * time.Millisecond)
		defer ticker.Stop()
		for {
			select {
			case <-ticker.C:
				cur := processed.Load()
				if cur >= total {
					return
				}
				fmt.Printf("\r⏳ Обработка: %d/%d (%.1f%%)", cur, total, float64(cur)/float64(total)*100)
			case <-done:
				return
			}
		}
	}()

	results := make([]Row, total)

	for i := int64(0); i < total; i += int64(*batchSize) {
		wg.Add(1)
		go func(start int64) {
			defer wg.Done()
			end := start + int64(*batchSize)
			if end > total {
				end = total
			}
			batch := all[start:end]
			processBatch(batch)
			copy(results[start:end], batch)
			processed.Add(end - start)
		}(i)
	}

	wg.Wait()
	close(done)
	fmt.Printf("\r✅ Обработано %d строк\n", total)

	out, err := os.Create(*outputPath)
	if err != nil {
		log.Fatalf("❌ Не удалось создать %s: %v", *outputPath, err)
	}
	defer out.Close()

	if err := json.NewEncoder(out).Encode(results); err != nil {
		log.Fatalf("❌ Ошибка записи JSON: %v", err)
	}
}
