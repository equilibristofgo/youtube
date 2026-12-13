//go:build !ruleguard

package service

import (
	"errors"
	"sync"
	"testing"

	"github.com/equilibristofgo/gojig/tmp/demo_10_sagas/domain"
)

var _ domain.SagaStore = (*fakeSagaStore)(nil)

type fakeSagaStore struct {
	mu        sync.Mutex
	executions map[string]*domain.SagaExecution
}

func newFakeSagaStore() *fakeSagaStore {
	return &fakeSagaStore{
		executions: make(map[string]*domain.SagaExecution),
	}
}

func (f *fakeSagaStore) Save(exec *domain.SagaExecution) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.executions[exec.OrderID] = exec
	return nil
}

func (f *fakeSagaStore) Get(orderID string) (*domain.SagaExecution, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	exec, ok := f.executions[orderID]
	if !ok {
		return nil, nil
	}
	return exec, nil
}

func (f *fakeSagaStore) UpdateStatus(orderID string, status domain.SagaState, step string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	if exec, ok := f.executions[orderID]; ok {
		exec.Status = status
		exec.LastStep = step
	}
	return nil
}

var _ domain.EventBus = (*fakeEventBus)(nil)

type fakeEventBus struct {
	mu             sync.Mutex
	subscribers    map[string][]func(payload []byte)
	publishedTopics []string
	failPayment    bool
}

func newFakeEventBus(failPayment bool) *fakeEventBus {
	return &fakeEventBus{
		subscribers:    make(map[string][]func(payload []byte)),
		publishedTopics: make([]string, 0),
		failPayment:    failPayment,
	}
}

func (f *fakeEventBus) Subscribe(topic string, handler func(payload []byte)) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.subscribers[topic] = append(f.subscribers[topic], handler)
	return nil
}

func (f *fakeEventBus) Publish(topic string, payload []byte) error {
	f.mu.Lock()
	f.publishedTopics = append(f.publishedTopics, topic)
	f.mu.Unlock()

	// Liberar mutex antes de invocar handlers para evitar deadlock
	var invokeTopic string
	switch topic {
	case "inventory/reserve":
		invokeTopic = "inventory/reserved"
	case "payment/charge":
		if f.failPayment {
			invokeTopic = "payment/failed"
		} else {
			invokeTopic = "payment/succeeded"
		}
	default:
		invokeTopic = topic
	}
	f.invokeHandlers(invokeTopic, payload)
	return nil
}

func (f *fakeEventBus) invokeHandlers(topic string, payload []byte) {
	f.mu.Lock()
	handlers := f.subscribers[topic]
	f.mu.Unlock()

	for _, h := range handlers {
		h(payload)
	}
}

func (f *fakeEventBus) PublishedTopics() []string {
	f.mu.Lock()
	defer f.mu.Unlock()
	topicList := make([]string, len(f.publishedTopics))
	copy(topicList, f.publishedTopics)
	return topicList
}

func TestStartSaga_Completed(t *testing.T) {
	store := newFakeSagaStore()
	bus := newFakeEventBus(false)
	orch := NewOrchestrator(store, bus)

	req := domain.OrderRequest{
		OrderID:      "ord-1",
		SKU:          "sku-1",
		Quantity:     2,
		AmountCents:  1000,
	}

	err := orch.StartSaga(req)
	if err != nil {
		t.Fatalf("StartSaga returned error: %v", err)
	}

	exec, _ := store.Get("ord-1")
	if exec.Status != domain.COMPLETED {
		t.Errorf("expected status COMPLETED, got %s", exec.Status.String())
	}

	if !contains(bus.PublishedTopics(), "inventory/reserve") {
		t.Error("expected inventory/reserve to be published")
	}
	if !contains(bus.PublishedTopics(), "payment/charge") {
		t.Error("expected payment/charge to be published")
	}
}

func TestStartSaga_PaymentFailedCompensates(t *testing.T) {
	store := newFakeSagaStore()
	bus := newFakeEventBus(true)
	orch := NewOrchestrator(store, bus)

	req := domain.OrderRequest{
		OrderID:      "ord-2",
		SKU:          "sku-2",
		Quantity:     3,
		AmountCents:  2000,
	}

	err := orch.StartSaga(req)
	if !errors.Is(err, ErrPaymentFailed) {
		t.Fatalf("expected ErrPaymentFailed, got %v", err)
	}

	exec, _ := store.Get("ord-2")
	if exec.Status != domain.COMPENSATED {
		t.Errorf("expected status COMPENSATED, got %s", exec.Status.String())
	}

	if !contains(bus.PublishedTopics(), "inventory/reserve") {
		t.Error("expected inventory/reserve to be published")
	}
	if !contains(bus.PublishedTopics(), "payment/charge") {
		t.Error("expected payment/charge to be published")
	}
	if !contains(bus.PublishedTopics(), "inventory/compensate") {
		t.Error("expected inventory/compensate to be published")
	}
}

func contains(slice []string, item string) bool {
	for _, s := range slice {
		if s == item {
			return true
		}
	}
	return false
}
