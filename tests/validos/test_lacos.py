from src.interpreter import executar_fonte


def test_while_zero_iteracoes():
    fonte = "x = 0; while (x < 0) { print(x); x = x + 1; }"
    assert executar_fonte(fonte) == []


def test_while_uma_iteracao():
    fonte = "x = 0; while (x < 1) { print(x); x = x + 1; }"
    assert executar_fonte(fonte) == ["0"]


def test_while_n_iteracoes():
    fonte = "x = 0; while (x < 3) { print(x); x = x + 1; }"
    assert executar_fonte(fonte) == ["0", "1", "2"]


def test_for_zero_iteracoes():
    fonte = "for (i = 0; i < 0; i = i + 1) { print(i); }"
    assert executar_fonte(fonte) == []


def test_for_uma_iteracao():
    fonte = "for (i = 0; i < 1; i = i + 1) { print(i); }"
    assert executar_fonte(fonte) == ["0"]


def test_for_n_iteracoes():
    fonte = "for (i = 0; i < 3; i = i + 1) { print(i); }"
    assert executar_fonte(fonte) == ["0", "1", "2"]


def test_for_incremento_dois():
    fonte = "for (i = 0; i < 6; i = i + 2) { print(i); }"
    assert executar_fonte(fonte) == ["0", "2", "4"]