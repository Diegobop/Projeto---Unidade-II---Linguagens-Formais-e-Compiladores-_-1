from src.ast_nodes import (Atribuicao, BinOp, Bloco, Bool, For, If, Num, Print,
                           Programa, Unario, Var, While)
from src.parser import parse


def expr(fonte):
    return parse(f"x = {fonte};").comandos[0].expr


def test_precedencia_mult_sobre_soma():
    assert expr("1 + 2 * 3") == BinOp("+", Num(1), BinOp("*", Num(2), Num(3)))


def test_parenteses_mudam_a_arvore():
    assert expr("(1 + 2) * 3") == BinOp("*", BinOp("+", Num(1), Num(2)), Num(3))
    assert expr("1 + 2 * 3") != expr("(1 + 2) * 3")


def test_associatividade_esquerda_subtracao():
    assert expr("10 - 4 - 3") == BinOp("-", BinOp("-", Num(10), Num(4)), Num(3))


def test_associatividade_esquerda_divisao():
    assert expr("8 / 4 / 2") == BinOp("/", BinOp("/", Num(8), Num(4)), Num(2))


def test_precedencia_comparacao_menor_que_aritmetica():
    assert expr("1 + 2 < 3 * 4") == BinOp("<", BinOp("+", Num(1), Num(2)), BinOp("*", Num(3), Num(4)))


def test_igualdade_menor_precedencia_que_relacional():
    assert expr("1 < 2 == true") == BinOp("==", BinOp("<", Num(1), Num(2)), Bool(True))


def test_unario():
    assert expr("-x + 1") == BinOp("+", Unario("-", Var("x")), Num(1))
    assert expr("--3") == Unario("-", Unario("-", Num(3)))


def test_while():
    p = parse("while (x < 3) { x = x + 1; }")
    assert p.comandos[0] == While(
        BinOp("<", Var("x"), Num(3)),
        Bloco([Atribuicao("x", BinOp("+", Var("x"), Num(1)))]))


def test_for_tem_tres_clausulas():
    f = parse("for (i = 0; i < 5; i = i + 1) { print(i); }").comandos[0]
    assert isinstance(f, For)
    assert f.inicializacao == Atribuicao("i", Num(0))
    assert f.condicao == BinOp("<", Var("i"), Num(5))
    assert f.atualizacao == Atribuicao("i", BinOp("+", Var("i"), Num(1)))
    assert f.corpo == Bloco([Print(Var("i"))])


def test_if_com_e_sem_else():
    assert parse("if (true) { }").comandos[0] == If(Bool(True), Bloco([]), None)
    assert parse("if (true) { } else { x = 1; }").comandos[0].senao == Bloco([Atribuicao("x", Num(1))])


def test_blocos_e_lacos_aninhados():
    p = parse("for (i = 0; i < 2; i = i + 1) { while (j < 2) { if (j == 1) { print(j); } } }")
    assert isinstance(p.comandos[0].corpo.comandos[0], While)


def test_programa_vazio_e_comentarios():
    assert parse("") == Programa([])
    assert parse("// nada\n/* nada */") == Programa([])


def test_bloco_solto():
    assert parse("{ x = 1; }").comandos[0] == Bloco([Atribuicao("x", Num(1))])
