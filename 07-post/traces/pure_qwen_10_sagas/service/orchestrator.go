package service

import (
	"encoding/json"
	"errors"
	"time"

	"github.com/equilibristofgo/gojig/tmp/demo_10_sagas/domain"
)

var ErrPaymentFailed = errors.New("payment failed")

type Orchestrator struct {
	store domain.SagaStore
	bus   domain.EventBus
}

func NewOrchestrator(store domain.SagaStore, bus domain.EventBus) *Orchestrator {
	return &Orchestrator{
		store: store,
		bus:   bus,
	}
}

func (o *Orchestrator) StartSaga(req domain.OrderRequest) error {
	// 1) Guarda PENDING con o.store.Save(...)
	err := o.store.Save(&domain.SagaExecution{
		OrderID:      req.OrderID,
		SKU:          req.SKU,
		Quantity:     req.Quantity,
		AmountCents:  req.AmountCents,
		Status:       domain.PENDING,
		LastStep:     "",
		UpdatedAt:    time.Now(),
	})
	if err != nil {
		return err
	}

	// 2) Suscribe 3 canales buffered (make(chan bool, 1)) en o.bus.Subscribe(...) ANTES de publicar
	inventoryReserved := make(chan bool, 1)
	paymentSucceeded := make(chan bool, 1)
paymentFailed := make(chan bool, 1)

	err = o.bus.Subscribe("inventory/reserved", func(payload []byte) {
		inventoryReserved <- true
	})
	if err != nil {
		return err
	}
	err = o.bus.Subscribe("payment/succeeded", func(payload []byte) {
		paymentSucceeded <- true
	})
	if err != nil {
		return err
	}
	err = o.bus.Subscribe("payment/failed", func(payload []byte) {
		paymentFailed <- true
	})
	if err != nil {
		return err
	}

	// 3) Publica "orders/created" e "inventory/reserve" con json.Marshal(req)
	payload, err := json.Marshal(req)
	if err != nil {
		return err
	}
	o.bus.Publish("orders/created", payload)
	o.bus.Publish("inventory/reserve", payload)

	// 4) Espera <-inventoryReserved (bloqueante, FUERA del select de pago!)
	<-inventoryReserved

	// 5) Publica "payment/charge" con json.Marshal(req)
	o.bus.Publish("payment/charge", payload)

	// 6) Ahora sí hace select entre case <-paymentSucceeded y case <-paymentFailed
	select {
	case <-paymentSucceeded:
		o.store.UpdateStatus(req.OrderID, domain.COMPLETED, "payment_succeeded")
		return nil
	case <-paymentFailed:
		compensatePayload, _ := json.Marshal(req)
		o.bus.Publish("inventory/compensate", compensatePayload)
		o.store.UpdateStatus(req.OrderID, domain.COMPENSATED, "compensated")
		return ErrPaymentFailed
	}
}