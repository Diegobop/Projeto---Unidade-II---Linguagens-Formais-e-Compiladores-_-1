# Resultados esperados:
# L001 - Rejeitar caracteres inválidos na linguagem.
# L002 - Rejeitar números malformados, como 1x e 2abc.
# L003 - Rejeitar comentários de bloco não fechados.
# Os testes também verificam a linha e a coluna em que os erros léxicos são identificados.

import pytest
from src.erros import ErroLexico
from src.lexer import tokenizar


@pytest.mark.parametrize("fonte,codigo,linha,coluna", [
    ("@", "L001", 1, 1),
    ("x = 1 @ 2;", "L001", 1, 7),
    ("x = $;", "L001", 1, 5),
    ("a ! b", "L001", 1, 3),
    ("x = 1x;", "L002", 1, 5),
    ("2abc", "L002", 1, 1),
    ("/* nunca fecha", "L003", 1, 1),
    ("x = 1;\n/* aberto\nlinha 3", "L003", 2, 1),
    ("/* termina com asterisco *", "L003", 1, 1),
])
def test_erros_lexicos(fonte, codigo, linha, coluna):
    with pytest.raises(ErroLexico) as e:
        tokenizar(fonte)
    assert (e.value.codigo, e.value.linha, e.value.coluna) == (codigo, linha, coluna)


def test_numero_malformado_nao_vira_dois_tokens():
    with pytest.raises(ErroLexico) as e:
        tokenizar("1x")
    assert "1x" in e.value.mensagem


def test_comentario_bloco_nao_fechado_nao_vira_divisao():
    with pytest.raises(ErroLexico) as e:
        tokenizar("/* abc")
    assert e.value.codigo == "L003"
