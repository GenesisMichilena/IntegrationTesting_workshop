"""Prueba 3 · Top-down: CLI + OrderService real, con FakeDb y pasarela simulada."""
from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb

def test_pago_rechazado_no_registra_pedido_ni_toca_stock(mocker):
    # Preparación: hay stock, pero la pasarela rechaza el cobro.
    db = FakeDb(stock={"CUADERNO": 10}, prices={"CUADERNO": 25.0})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {"approved": False, "reason": "insufficient_funds"}
    servicio = OrderService(db, pasarela)

    # Ejecución desde la capa superior (CLI).
    mensaje = cli.run_order(servicio, "CUADERNO", 2, "tok_sin_fondos")

    #Comprobaciones
    pasarela.charge.assert_called_once_with("tok_sin_fondos", 58.0)
    assert mensaje.startswith("ERROR: pago rechazado")
    assert db.orders == {}
    assert db.get_stock("CUADERNO") == 10