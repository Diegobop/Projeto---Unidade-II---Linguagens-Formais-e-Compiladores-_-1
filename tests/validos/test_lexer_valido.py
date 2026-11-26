import pytest
from src.lexer import tokenizar


def tipos(fonte):
    return [t.tipo for t in tokenizar(fonte)][:-1]


def test_atribuicao_simples():
    assert tipos("x = 10;") == ["ID", "ATRIB", "INT", "PONTO_VIRGULA"]


@pytest.mark.parametrize("palavra,tipo", [
    ("if", "IF"), ("else", "ELSE"), ("while", "WHILE"), ("for", "FOR"),
    ("print", "PRINT"), ("true", "TRUE"), ("false", "FALSE"),
])
def test_palavras_reservadas(palavra, tipo):
    assert tipos(palavra) == [tipo]


def test_reservada_como_prefixo_de_identificador():
    assert tipos("format whiled iff") == ["ID", "ID", "ID"]

@pytest.mark.parametrize("op,tipo", [
    ("+", "MAIS"), ("-", "MENOS"), ("*", "MULT"), ("/", "DIV"),
    ("<", "MENOR"), (">", "MAIOR"), ("<=", "MENOR_IGUAL"), (">=", "MAIOR_IGUAL"),
    ("==", "IGUAL"), ("!=", "DIFERENTE"), ("=", "ATRIB"),
])
def test_operadores(op, tipo):
    assert tipos(op) == [tipo]


def test_operadores_compostos_sem_espaco():
    assert tipos("a<=b==c!=d") == ["ID", "MENOR_IGUAL", "ID", "IGUAL", "ID", "DIFERENTE", "ID"]
    assert tipos("x=-1") == ["ID", "ATRIB", "MENOS", "INT"]


def test_comentario_de_linha_e_descartado():
    assert tipos("x = 1; // isto e ignorado\ny = 2;") == \
        ["ID", "ATRIB", "INT", "PONTO_VIRGULA", "ID", "ATRIB", "INT", "PONTO_VIRGULA"]


def test_comentario_de_bloco_multilinha():
    assert tipos("a /* varias\nlinhas ** */ b") == ["ID", "ID"]


def test_comentario_bloco_com_asteriscos():
    assert tipos("/***/ x /* * / */ y") == ["ID", "ID"]


def test_divisao_nao_e_comentario():
    assert tipos("6 / 3") == ["INT", "DIV", "INT"]


def test_posicoes_linha_coluna():
    toks = tokenizar("x = 1;\n  y = 2;")
    assert (toks[0].linha, toks[0].coluna) == (1, 1)
    y = [t for t in toks if t.lexema == "y"][0]
    assert (y.linha, y.coluna) == (2, 3)


def test_entrada_vazia_so_tem_eof():
    assert [t.tipo for t in tokenizar("")] == ["EOF"]
    assert [t.tipo for t in tokenizar("  \n\t // so comentario")] == ["EOF"]
