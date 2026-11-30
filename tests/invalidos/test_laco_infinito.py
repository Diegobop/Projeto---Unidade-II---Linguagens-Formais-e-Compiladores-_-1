# Resultado esperado:
# M006 - Interromper um laço infinito ao exceder
# o limite de 100 iterações.
# O interpretador deve lançar ErroSemantico com o
# código M006, evitando o travamento da suíte de testes.

import pytest
from src.erros import ErroSemantico
from src.interpreter import executar_fonte


def test_while_infinito():
    with pytest.raises(ErroSemantico) as e:
        executar_fonte(
            "while (true) { }",
            max_iteracoes=100
        )

    assert e.value.codigo == "M006"