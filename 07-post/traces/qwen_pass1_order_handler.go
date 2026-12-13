package handler

import (
	"encoding/json"
	"errors"
	"net/http"
	"time"

	"github.com/lib/pq"
)

// OrderRequest represents the incoming JSON payload for creating an order.
type OrderRequest struct {
	OrderID     string  `json:"order_id"`
	SKU         string  `json:"sku"`
	Quantity    int64   `json:"quantity"`
	AmountCents int64   `json:"amount_cents"`
}

// OrderHandler handles incoming HTTP order saga requests.
type OrderHandler struct {
	db *pq.DB
}

// NewOrderHandler creates a new instance of OrderHandler with the provided database connection.
func NewOrderHandler(db *pq.DB) *OrderHandler {
	return &OrderHandler{db: db}
}

// HandleCreateOrder processes POST /sagas/orders.
func (h *OrderHandler) HandleCreateOrder(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var req OrderRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "Invalid JSON payload", http.StatusBadRequest)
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
		RETURNING order_id
	`

	var returnedOrderID string
	err := h.db.QueryRow(query,
		req.OrderID,
		req.SKU,
		req.Quantity,
		req.AmountCents,
		"PENDING",
		"INIT",
		now,
	).Scan(&returnedOrderID)

	if err != nil {
		// Handle unique constraint violation if order_id already exists
		if errors.Is(err, pq.ErrUniqueViolation) {
			http.Error(w, "Order ID already exists", http.StatusConflict)
			return
		}
		http.Error(w, "Failed to persist order state", http.StatusInternalServerError)
		return
	}

	// Return 201 Created with the order ID in the response body
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)

	responseBody := map[string]string{
		"order_id": returnedOrderID,
		"status":   "PENDING",
	}
	json.NewEncoder(w).Encode(responseBody)
}
