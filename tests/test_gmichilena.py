"""Prueba 1 · Bottom-up: PaymentGateway real con la respuesta HTTP simulada."""

from app.payment_gateway import PaymentGateway


def test_pasarela_aprueba_pago_con_http_200(requests_mock):
    # Preparación: el proveedor externo responde 200 con un id de transacción.
    endpoint = requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        status_code=200,
        json={"transaction_id": "tx_123"},
    )
    pasarela = PaymentGateway()

    # Ejecución: se usa el código real del cliente HTTP.
    resultado = pasarela.charge("tok_visa", 17.4)

    # Comprobaciones: traducción de la respuesta y petición enviada.
    assert resultado == {"approved": True, "transaction_id": "tx_123"}
    assert endpoint.call_count == 1
    assert endpoint.last_request.json() == {"card_token": "tok_visa", "amount": 17.4}
