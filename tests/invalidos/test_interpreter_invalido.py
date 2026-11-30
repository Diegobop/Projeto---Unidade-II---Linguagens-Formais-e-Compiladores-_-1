# Resultados esperados:
# M001 - Rejeitar o uso de variáveis não definidas.
# M002 - Rejeitar divisão por zero.
# M003 - Rejeitar operações com tipos incompatíveis.
# M004 - Rejeitar condições não booleanas.
# M005 - Rejeitar atribuições com tipos incompatíveis.
# M006 - Interromper laços que excedem o limite de iterações.
# Todos os casos devem lançar ErroSemantico
# com o respectivo código de erro esperado.

import pytest
from src.erros import ErroSemantico
from src.interpreter import executar_fonte


@pytest.mark.parametrize("fonte,codigo", [
    ("print(x);", "M001"),
    ("print(10 / 0);", "M002"),
    ("print(true + 1);", "M003"),
    ("x = 1; while (x) { }", "M004"),
    ("x = 10; x = true;", "M005"),
    ("for (i = 0; j < 3; i = i + 1) { }", "M001"),
])
def test_entradas_invalidas(fonte, codigo):
    with pytest.raises(ErroSemantico) as e:
        executar_fonte(fonte)

    assert e.value.codigo == codigo


def test_limite_iteracoes_for():
    with pytest.raises(ErroSemantico) as e:
        executar_fonte(
            "for (i = 0; i < 3; i = i) { }",
            max_iteracoes=100
        )

    assert e.value.codigo == "M006"