from src.ast_nodes import (Atribuicao, BinOp, Bloco, For, Num, Print, Programa,
                           Var, While, formatar_ast)
from src.parser import parse


def test_ast_1_mais_2_vezes_3():
    ast = parse("x = 1 + 2 * 3;")
    assert ast == Programa([Atribuicao("x", BinOp("+", Num(1), BinOp("*", Num(2), Num(3))))])


def test_ast_parenteses_desaparecem_mas_estrutura_permanece():
    ast = parse("x = (1 + 2) * 3;")
    assert ast == Programa([Atribuicao("x", BinOp("*", BinOp("+", Num(1), Num(2)), Num(3)))])
    assert parse("x = ((1));") == parse("x = 1;")
    assert parse("x = 1 + (2 * 3);") == parse("x = 1 + 2 * 3;")


def test_ast_for_com_tres_clausulas():
    f = parse("for (i = 0; i < 3; i = i + 1) { print(i); }").comandos[0]
    esperado = For(
        Atribuicao("i", Num(0)),
        BinOp("<", Var("i"), Num(3)),
        Atribuicao("i", BinOp("+", Var("i"), Num(1))),
        Bloco([Print(Var("i"))]),
    )
    assert f == esperado


def test_ast_while_tem_condicao_e_corpo():
    w = parse("while (x > 0) { x = x - 1; }").comandos[0]
    assert w == While(BinOp(">", Var("x"), Num(0)), Bloco([Atribuicao("x", BinOp("-", Var("x"), Num(1)))]))


def test_formatar_ast_indentado():
    txt = formatar_ast(parse("x = 1 + 2 * 3;"))
    assert txt.splitlines() == [
        "Programa",
        "  comandos[0]: Atribuicao(nome='x')",
        "    expr: BinOp(op='+')",
        "      esq: Num(valor=1)",
        "      dir: BinOp(op='*')",
        "        esq: Num(valor=2)",
        "        dir: Num(valor=3)",
    ]


def test_posicoes_ficam_fora_da_igualdade_mas_existem():
    a = parse("x = 1;")
    b = parse("\n\n   x   =   1 ;")
    assert a == b
    assert (b.comandos[0].linha, b.comandos[0].coluna) == (3, 4)
