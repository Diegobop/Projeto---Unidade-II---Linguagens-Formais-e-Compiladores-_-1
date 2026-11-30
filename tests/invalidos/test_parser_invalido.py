# Resultados esperados:
# S001 - Rejeitar comandos com tokens obrigatórios ausentes ou inesperados.
# S002 - Rejeitar expressões inválidas ou incompletas.
# S003 - Rejeitar comandos sintaticamente inválidos.
# S004 - Rejeitar laços for com cláusulas ausentes ou malformadas.
# S005 - Rejeitar estruturas de controle sem bloco obrigatório.
# S006 - Rejeitar blocos não fechados.
# Verificar a posição e a mensagem do erro no for sem atualização.
# Garantir que erros léxicos sejam propagados antes da análise sintática.

import pytest
from src.erros import ErroSintatico
from src.parser import parse


@pytest.mark.parametrize("fonte,codigo", [
    ("x = (1 + ;", "S002"),
    ("x = ;", "S002"),
    ("x = 1 + * 2;", "S002"),
    ("print();", "S002"),
    ("x = 1", "S001"),
    ("x = (1 + 2;", "S001"),
    ("x 5;", "S001"),
    ("print(1;", "S001"),
    ("while x < 3) { }", "S001"),
    ("if (true { }", "S001"),
    ("}", "S003"),
    ("5 + 3;", "S003"),
    ("else { }", "S003"),
    ("for (i = 0; i < 10) { print(i); }", "S004"),
    ("for (i = 0; i < 10; ) { }", "S004"),
    ("for (; i < 10; i = i + 1) { }", "S004"),
    ("for (i = 0; ; i = i + 1) { }", "S004"),
    ("for (i = 0 i < 10; i = i + 1) { }", "S004"),
    ("for (i < 10; i < 5; i = i + 1) { }", "S004"),
    ("for (i = 0; i < 10; i + 1) { }", "S004"),
    ("for (i = 0; i < 10; i = i + 1; j = 1) { }", "S001"),
    ("while (true) x = 1;", "S005"),
    ("if (true) print(1);", "S005"),
    ("for (i = 0; i < 1; i = i + 1) print(i);", "S005"),
    ("while (true) { x = 1;", "S006"),
    ("{ { }", "S006"),
])
def test_entradas_invalidas(fonte, codigo):
    with pytest.raises(ErroSintatico) as e:
        parse(fonte)
    assert e.value.codigo == codigo


def test_for_sem_atualizacao_aponta_posicao_do_problema():
    with pytest.raises(ErroSintatico) as e:
        parse("for (i = 0; i < 10) { }")
    assert (e.value.linha, e.value.coluna) == (1, 19)
    assert "atualização" in e.value.mensagem


def test_erros_lexicos_propagam_antes_do_parser():
    from src.erros import ErroLexico
    with pytest.raises(ErroLexico):
        parse("x = 1 @ 2;")
