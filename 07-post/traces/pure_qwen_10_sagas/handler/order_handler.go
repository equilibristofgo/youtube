package handler

import (
	"encoding/json"
	"net/http"

	"github.com/equilibristofgo/gojig/tmp/demo_10_sagas/domain"
)

// OrderHandler maneja las solicitudes HTTP para iniciar sagas de pedidos.
type OrderHandler struct {
	sagaStarter SagaStarter
}

// SagaStarter es la interfaz para iniciar una saga.
type SagaStarter interface {
	StartSaga(req domain.OrderRequest) error
}

// NewOrderHandler crea una nueva instancia de OrderHandler inyectando SagaStarter.
func NewOrderHandler(sagaStarter SagaStarter) *OrderHandler {
	return &OrderHandler{
		sagaStarter: sagaStarter,
	}
}

// HandleCreateOrder procesa POST /sagas/orders.
func (h *OrderHandler) HandleCreateOrder(w http.ResponseWriter, r *http.Request) {
	// Leer cuerpo de la solicitud
	var req domain.OrderRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, `{"error": "Invalid request payload"}`, http.StatusBadRequest)
		return
	}

	// Validar campos obligatorios de openapi.yaml: order_id, sku, quantity, amount_cents
	if req.OrderID == "" || req.SKU == "" || req.Quantity < 1 || req.AmountCents < 1 {
		http.Error(w, `{"error": "Missing or invalid required fields"}`, http.StatusBadRequest)
		return
	}

	// Iniciar la saga
	if err := h.sagaStarter.StartSaga(req); err != nil {
		http.Error(w, `{"error": "Failed to start saga"}`, http.StatusInternalServerError)
		return
	}

	// Responder 201 Created con el recurso creado
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)

	response := map[string]interface{}{
		"order_id":     req.OrderID,
		"sku":          req.SKU,
		"quantity":     req.Quantity,
		"amount_cents": req.AmountCents,
		"status":       "PENDING",
	}

	json.NewEncoder(w).Encode(response)
}

