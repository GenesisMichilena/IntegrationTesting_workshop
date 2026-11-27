
"""Prueba 4 · Top-down: CLI main() + OrderService real, con FakeDb y pasarela simulada."""

from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_rechaza_pedido_sin_stock_sin_cobrar(mocker, capsys):
    # Preparación: solo queda 1 cuaderno y el usuario pide 2.
    db = FakeDb(stock={"CUADERNO": 1}, prices={"CUADERNO": 25.0})
    pasarela = mocker.Mock(spec=PaymentGateway)
    mocker.patch("app.cli.build_service", return_value=OrderService(db, pasarela))
    mocker.patch("builtins.input", side_effect=["cuaderno", "2", "tok_visa"])

    # Ejecución
    codigo = cli.main()

    # Comprobaciones
    salida = capsys.readouterr().out
    assert codigo == 1
    assert salida.startswith("ERROR: sin stock")
    assert "solicitado=2, disponible=1" in salida
    pasarela.charge.assert_not_called()
    assert db.orders == {}
    assert db.get_stock("CUADERNO") == 1
