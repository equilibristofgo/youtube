package handler

import (
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"time"

	"github.com/equilibristofgo/gojig/tmp/demo_10_sagas/internal/db"
)

// OrderHandler handles incoming HTTP order saga requests.
type OrderHandler struct {
	db *sql.DB
}

// NewOrderHandler creates a new instance of OrderHandler.
func NewOrderHandler(database *sql.DB) *OrderHandler {
	return &OrderHandler{db: database}
}

// RegisterRoutes registers the order saga routes on the provided mux.
func (h *OrderHandler) RegisterRoutes(mux *http.ServeMux) {
	mux.HandleFunc("/sagas/orders", h.HandleCreateOrder)
}

// CreateOrderRequest represents the incoming JSON payload.
type CreateOrderRequest struct {
	OrderID    string  `json:"order_id"`
	SKU        string  `json:"sku"`
	Quantity   int64   `json:"quantity"`
	AmountCents int64 `json:"amount_cents"`
}

// HandleCreateOrder processes POST /sagas/orders.
func (h *OrderHandler) HandleCreateOrder(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var req CreateOrderRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "Invalid request payload", http.StatusBadRequest)
		return
	}

	// Basic validation based on OpenAPI constraints
	if req.Quantity < 1 {
		http.Error(w, "Quantity must be at least 1", http.StatusBadRequest)
		return
	}
	if req.AmountCents < 1 {
		http.Error(w, "Amount cents must be at least 1", http.StatusBadRequest)
		return
	}

	// Persist state PENDING in saga_executions
	now := time.Now()
	query := `
		INSERT INTO saga_executions (order_id, sku, quantity, amount_cents, status, last_step, updated_at)
		VALUES ($1, $2, $3, $4, $5, $6, $7)
	`

	_, err := h.db.Exec(query,
		req.OrderID,
		req.SKU,
		req.Quantity,
		req.AmountCents,
		"PENDING",
		"INITIAL",
		now,
	)

	if err != nil {
		http.Error(w, "Failed to persist order state", http.StatusInternalServerError)
		return
	}

	// Return 201 Created
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
}
