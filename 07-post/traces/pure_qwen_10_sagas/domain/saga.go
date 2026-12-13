//go:build !ruleguard

package domain

import "time"

// ====================
// Tipos del Contrato
// ====================

// OrderRequest representa la solicitud HTTP para iniciar una saga de pedidos.
// Extraído de openapi.yaml: POST /sagas/orders
type OrderRequest struct {
	OrderID    string `json:"order_id"`
	SKU        string `json:"sku"`
	Quantity   int    `json:"quantity"`
	AmountCents int64  `json:"amount_cents"`
}

// SagaState enum de estados de ejecución de saga.
// Extraído de openapi.yaml: GET /sagas/orders/{id}
type SagaState int

const (
	// PENDING indica que la saga está esperando ser procesada.
	PENDING SagaState = iota
	// COMPLETED indica que la saga se completó exitosamente.
	COMPLETED
	// COMPENSATED indica que la saga fue compensada (rollback).
	COMPENSATED
)

// String retorna la representación textual del estado.
func (s SagaState) String() string {
	switch s {
	case PENDING:
		return "PENDING"
	case COMPLETED:
		return "COMPLETED"
	case COMPENSATED:
		return "COMPENSATED"
	default:
		return "UNKNOWN"
	}
}

// SagaExecution representa el estado persistente de una ejecución de saga.
// Extraído de sql/schema.sql: tabla saga_executions
type SagaExecution struct {
	OrderID      string    `json:"order_id"`
	SKU          string    `json:"sku"`
	Quantity     int       `json:"quantity"`
	AmountCents  int64     `json:"amount_cents"`
	Status       SagaState `json:"status"`
	LastStep     string    `json:"last_step"`
	UpdatedAt    time.Time `json:"updated_at"`
}

// ====================
// Interfaces de Puertos (Ports)
// ====================

// SagaStore es el puerto de salida para persistir y recuperar ejecuciones de saga.
// Mapeo conceptual de la tabla saga_executions (sql/schema.sql).
// Implementación concreta en repo/saga_store.go que usa database/sql.
type SagaStore interface {
	// Save persiste una ejecución de saga.
	// Devuelve un error si la operación falla.
	Save(execution *SagaExecution) error

	// Get recupera una ejecución de saga por order_id.
	// Devuelve nil si no se encuentra.
	Get(orderID string) (*SagaExecution, error)

	// UpdateStatus actualiza el estado de una ejecución de saga.
	UpdateStatus(orderID string, status SagaState, step string) error
}

// EventBus es el puerto de salida para publicar eventos del saga.
// Mapeo conceptual de los canales MQTT (asyncapi.yaml).
// Implementación concreta en adapter/mqtt_event_bus.go que usa MQTT client.
type EventBus interface {
	// Publish emite un evento a un tema MQTT.
	// topic: ej. "orders/created", "inventory/reserve", "payment/charge"
	// payload: JSON serializado del evento.
	Publish(topic string, payload []byte) error

	// Subscribe suscribe un canal a un tema MQTT.
	// handler es la función que se ejecuta cuando se recibe un mensaje.
	Subscribe(topic string, handler func(payload []byte)) error
}

// ====================
// Comandos y Eventos del Saga (MQTT Topics de asyncapi.yaml)
// ====================

// InventoryReserveCommand es el comando para reservar inventario.
// asyncapi: inventory/reserve
type InventoryReserveCommand struct {
	OrderID    string `json:"order_id"`
	SKU        string `json:"sku"`
	Quantity   int    `json:"quantity"`
	AmountCents int64  `json:"amount_cents"`
}

// InventoryReservedEvent es el evento de confirmación de reserva.
// asyncapi: inventory/reserved
type InventoryReservedEvent struct {
	OrderID string `json:"order_id"`
	SKU     string `json:"sku"`
}

// InventoryCompensateCommand es el comando para compensar (liberar) inventario.
// asyncapi: inventory/compensate
type InventoryCompensateCommand struct {
	OrderID string `json:"order_id"`
	SKU     string `json:"sku"`
}

// PaymentChargeCommand es el comando para cobrar al cliente.
// asyncapi: payment/charge
type PaymentChargeCommand struct {
	OrderID    string `json:"order_id"`
	AmountCents int64 `json:"amount_cents"`
}

// PaymentSucceededEvent es el evento de confirmación de cobro exitoso.
// asyncapi: payment/succeeded
type PaymentSucceededEvent struct {
	OrderID string `json:"order_id"`
}

// PaymentFailedEvent es el evento de fallo en el cobro.
// asyncapi: payment/failed
type PaymentFailedEvent struct {
	OrderID string `json:"order_id"`
}
