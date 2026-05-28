package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
)

type Input struct {
	Features []float64 `json:"features"`
}

type Output struct {
	Prediction float64 `json:"prediction"`
	Model      string  `json:"model"`
}

func predictHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Only POST allowed", http.StatusMethodNotAllowed)
		return
	}

	var inp Input
	if err := json.NewDecoder(r.Body).Decode(&inp); err != nil {
		http.Error(w, "Invalid JSON", http.StatusBadRequest)
		return
	}

	// Заглушка: реальная инференция будет здесь
	pred := float64(len(inp.Features)) * 1.5

	out := Output{Prediction: pred, Model: "go-linear-v1"}
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(out)
}

func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8888"
	}

	http.HandleFunc("/predict", predictHandler)
	log.Printf("Server starting on :%s", port)
	log.Fatal(http.ListenAndServe(":"+port, nil))
}
