from pathlib import Path
from src.interpreter import executar_fonte


def test_precedencia_aritmetica():
    assert executar_fonte("print(1 + 2 * 3);") == ["7"]


def test_divisao_inteira_negativa():
    assert executar_fonte("print(-7 / 2);") == ["-3"]


def test_if_condicao_verdadeira():
    assert executar_fonte(
        "if (true) { print(1); } else { print(2); }"
    ) == ["1"]


def test_if_condicao_falsa():
    assert executar_fonte(
        "if (false) { print(1); } else { print(2); }"
    ) == ["2"]


def test_programa_valido_completo():
    fonte = Path("exemplos/programa_valido.ml").read_text(
        encoding="utf-8"
    )

    assert executar_fonte(fonte) == [
        "30", "10", "9", "8", "7", "6",
        "5", "4", "3", "2", "1", "0"
    ]