# O Labirinto do Minotauro II

**O Fio sob a Pedra** · Aventura textual em português · Python 3.8+

```text
        +---+ +-------+   +-------+ +---+
        | +-+ | +---+ |   | +---+ | +-+ |
        | +---+ |   | +---+ |   | +---+ |
        +-------+   +-------+   +-------+
```

> Seja bem-vindo, oferenda. Sob seus pés, alguma coisa enorme arrasta o ferro pela pedra.

Você é um tributo de Atenas encerrado no labirinto de Creta. Explore **10 salas ilustradas em ASCII**, use as pistas de um corredor para atravessar o próximo e descubra **três desfechos** para a sua fuga.

## Como jogar

Em um terminal aberto na pasta do jogo, execute:

```sh
python labirinto_do_minotauro_v2.py
```

O jogo usa apenas a biblioteca padrão do Python. Digite `jogar` no menu e comece com `examinar`.

| Comando | Ação |
| --- | --- |
| `norte`, `sul`, `leste`, `oeste` | Anda na direção escolhida. Atalhos: `n`, `s`, `l`, `o`. |
| `voltar` | Refaz o último passo. |
| `examinar` | Investiga a sala e registra a pista no diário. |
| `sala` | Mostra a cena, as passagens e as ações locais. |
| `mapa`, `diário`, `inventário` | Consulta os lugares visitados, as pistas e os itens. |
| `salvar` | Grava a partida. Use `continuar` no menu para retomá-la. |

O arquivo de gravação fica na mesma pasta do jogo. Se perder vigor, volte à cisterna e use `descansar`. Na arena, observe o movimento do Minotauro antes de agir.

## Créditos

A v2 parte do jogo original de **BlackBoldCat** e usa sua arte ASCII do Minotauro na abertura e na arena.
