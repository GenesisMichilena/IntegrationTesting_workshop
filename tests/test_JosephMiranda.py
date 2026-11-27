"""Prueba 2 · Bottom-up: OrderService + PaymentGateway real + FakeDb."""
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb
def test_pedido_aprobado_registra_pedido_y_descuenta_stock(requests_mock):
    # Preparación: 9 tazas a 7.5; el proveedor aprueba el cobro.
    requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        status_code=200,
        json={"transaction_id": "tx_555"},
    )
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    servicio = OrderService(db, PaymentGateway())
    # Ejecución
    resultado = servicio.place_order("TAZA", 2, "tok_visa")
    # Comprobaciones: total con IVA 16 % = 2 * 7.5 * 1.16 = 17.4
    assert resultado == {"order_id": "ORD-1", "total": 17.4, "status": "CONFIRMED"}
    assert db.orders["ORD-1"] == {
        "product_id": "TAZA",
        "quantity": 2,
        "total": 17.4,
        "transaction_id": "tx_555",
    }
    # Quedan 9 - 2 = 7 unidades.
    assert db.get_stock("TAZA") == 7