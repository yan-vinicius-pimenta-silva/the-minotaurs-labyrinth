# -*- coding: utf-8 -*-
"""O Labirinto do Minotauro II. Execute com Python 3.8 ou superior."""

import json
import os
import shutil
import tempfile
import textwrap
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path


SAVE = Path(__file__).resolve().with_name("labirinto_do_minotauro_v2.save.json")

BULL = r"""                                                               
                                                              _( (~\
       _ _                        /                          ( \> > \
   -/~/ / ~\                     :;                \       _  > /(~\/
  || | | /\ ;\                   |l      _____     |;     ( \/ /   /
  _\\)\)\)/ ;;;                  `8o __-~     ~\   d|      \   \  //
 ///(())(__/~;;\                  "88p;.  -. _\_;.oP        (_._/ /
(((__   __ \\   \                  `>,% (\  (\./)8"         ;:'  i
)))--`.'-- (( ;,8 \               ,;%%%:  ./V^^^V'          ;.   ;.
((\   |   /)) .,88  `: ..,,;;;;,-::::::'_::\   ||\         ;[8:   ;
 )|  ~-~  |(|(888; ..``'::::8888oooooo.  :\`^^^/,,~--._    |88::| |
  \ -===- /|  \8;; ``:.      oo.8888888888:`((( o.ooo8888Oo;:;:'  |
 |_~-___-~_|   `-\.   `        `o`88888888b` )) 888b88888P""'     ;
  ;~~~~;~~         "`--_`.       b`888888888;(.,"888b888"  ..::;-'
   ;      ;              ~"-....  b`8888888:::::.`8888. .:;;;''
      ;    ;                 `:::. `:::OOO:::::::.`OO' ;;;''
 :       ;                     `.      "``::::::''    .'
    ;                           `.   \_              /
  ;       ;                       +:   ~~--  `:'  -';
                                   `:         : .::/
      ;                            ;;+_  :::. :..;;;   """

TITLE = r"""
    +---+ +-------+   +-------+ +---+
    | +-+ | +---+ |   | +---+ | +-+ |
    | +---+ |   | +---+ |   | +---+ |
    +-------+   +-------+   +-------+
"""


@dataclass(frozen=True)
class Room:
    title: str
    art: str
    entry: str
    clue: str
    exits: dict


ROOMS = {
    "cruz": Room("A encruzilhada", r"""
                __||__
          _____/      \_____
          _____   ()   _____
               \__  __/
                  ||
""", "Há um copo de barro sob a goteira. Quatro corredores partem da cisterna. "
     "A porta de Atenas se fechou atrás de você.",
     "Alguém riscou quatro marcas no copo: uma pena ao norte, um pulmão ao sul, "
     "uma chama a leste e um chifre a oeste. A água é boa para descansar.",
     {"norte": "placas", "sul": "gas", "leste": "fenda", "oeste": "limiar"}),
    "placas": Room("O corredor das flechas", r"""
         | ->   ->   ->   -> |
         |___.___.___.___.___|
         /___/___/___/___/  /
        /___/___/___/___/  /
""", "Dimitrios, o artesão do porto, jaz sobre uma placa. Você reconhece as "
     "sandálias que ele mesmo remendava com linha azul.",
     "No bolso de Dimitrios há um desenho do piso. A estreita borda junto à parede "
     "não toca as placas. Sua última anotação: 'Pela borda, até a oficina.'",
     {"norte": "oficina", "sul": "cruz"}),
    "oficina": Room("A oficina de Dédalo", r"""
             __       _/\
            /__\      \/
          __|__|___o==[]===o__
         |____________________|
           ||              ||
""", "Uma comporta de bronze ocupa a bancada. Três discos controlam o vento "
     "nos dutos do palácio. Na parede alguém pregou uma canção de ninar.",
     "Os discos trazem SOL, LUA e MAR. Na margem do projeto: 'Primeiro o que "
     "aquece a cera. Depois o que ergue a maré. Por fim o que recebeu meu filho.' "
     "A canção começa assim: 'Astérion, meu pequeno, dorme até voltar a luz.'",
     {"sul": "placas"}),
    "gas": Room("O pulmão de Creta", r"""
             )  ~ (     ~  )
          .-(  ~   ) ~   (-.
          |  \____/ \____/ |
          |____[]_____[]___|
""", "O corredor desce até uma grelha. Do outro lado há uma porta com sete riscos infantis.",
     "A névoa púrpura vem de um duto marcado com o compasso de Dédalo. A roda "
     "da válvula fica do outro lado do teto, na oficina ao norte.",
     {"norte": "cruz", "sul": "celas"}),
    "celas": Room("Os sete de Atenas", r"""
          || || || || || ||
          || || || [] || ||
          || || || || || ||
          ||_||_||_||_||_||
""", "Sete atenienses esperam junto a uma grade. A mais nova enrola um fio "
     "vermelho no pulso. Pelo ferro passam cheiro de sal e ruído de remos.",
     "A tranca tem a boca quadrada. Uma chave de fundidor caberia nela. "
     "A moça se chama Melita. Foi ela quem estendeu o fio desde o cais.",
     {"norte": "gas", "sul": "cais"}),
    "cais": Room("O cais sob a ilha", r"""
                |\
                | \    __
           _____|__\__/ /
           \___________/
          ~~  ~~~  ~~  ~~
""", "Uma barca de pesca balança no escuro. Há oito bancos. Melita solta o fio "
     "do pulso e começa a contar os remos.",
     "A corrente muda ao cair da tarde. Ainda dá tempo de embarcar com os sete. "
     "No alto da escada o animal continua andando em círculos.",
     {"norte": "celas"}),
    "fenda": Room("A fenda de Aquiles", r"""
          |_____|__ /|____|
          |__|_____/ __|__|
          |_____|  \|_____|
          |__|_____/ __|__|
""", "Uma lasca de luz corta a parede à direita. Mais adiante a galeria desaparece na escuridão.",
     "A pedra lascada cede ao toque. Pelas frestas você distingue a ponta de uma "
     "lança e o bico de uma lamparina. Dá para abrir a fenda.",
     {"oeste": "cruz", "leste": "forja"}),
    "forja": Room("A forja de Hefesto", r"""
                (  )
                 )(
            _____/\______
            \___________/
                |__|
             ___/  \___
""", "O óleo da lamparina revela uma bigorna. Uma chave pende de um prego. "
     "Sob a fuligem há marcas de mãos pequenas.",
     "A chave tem haste quadrada. Debaixo dela se lê: 'Para que meu filho "
     "possa um dia abrir as portas que me obrigaram a fazer.'",
     {"oeste": "fenda"}),
    "limiar": Room("O corredor dos gigantes", r"""
           /|             |\
          / |    o   o    | \
         /  |             |  \
        /___|_____________|___\
""", "Dois olhos vermelhos acompanham sua chegada. Há um sulco no chão, "
     "da largura da lâmina de um machado.",
     "Pelos arranhões você recompõe a luta: o machado desce reto, os chifres "
     "investem baixo, o ferro fica preso no chão. Ao ouvir vozes, a fera hesita.",
     {"leste": "cruz", "oeste": "arena"}),
    "arena": Room("A casa de Astérion", BULL,
     "O Minotauro fecha o caminho. No cabo do machado há sete riscos infantis.",
     "Ele inclina a cabeça como se esperasse que alguém o chamasse pelo nome.",
     {"leste": "limiar"}),
}

RELICS = {
    "armas": "Armadura e lança de Aquiles. No bronze: 'atacar com todas as minhas forças'.",
    "luz": "Lamparina de azeite. A chama atravessa a galeria a leste.",
    "chave": "Chave de fundidor. A haste quadrada está polida pelo uso.",
    "fio": "Fio de Melita. Um caminho da casa de Astérion até o mar.",
}
ENDINGS = {
    "asas": ("O apito de Pégaso", r"""
               __/|    __/|
           ___/  /____/  /    ,/|
           \__   ___    /____/  |
              \_/   \____   _   /
                         | / | /
                         |/  |/
""", "A lança encontra a abertura sob o braço do gigante. Quando ele cai, um "
     "apito de osso rola até sua mão. Você sopra. Pégaso rompe o teto de caniços "
     "e o leva sobre o mar. Lá embaixo, Creta cabe na palma da sua mão."),
    "mare": ("O oitavo remo", ROOMS["cais"].art,
     "Sete vozes contam o compasso. Você segura o oitavo remo. Quando os guardas "
     "descem ao cais, a maré já apagou o rastro da barca. Anos depois, no porto "
     "de Atenas, Melita ainda guarda um carretel de linha vermelha."),
    "nome": ("O nome sob os chifres", r"""
            __      __
           (  \____/  )
            \__    __/        __
               \__/   o------/  \___
                     /|\
                     / \
""", "Ao ouvir 'Astérion', ele pousa o machado. Você põe o fio em sua mão. "
     "No cais, Melita estende uma prancha entre a barca e a pedra. Pela primeira "
     "vez em sua vida, o filho de Creta precisa baixar os chifres para entrar num barco."),
}


@dataclass
class Game:
    room: str = "cruz"
    trail: list = field(default_factory=list)
    seen: list = field(default_factory=lambda: ["cruz"])
    notes: list = field(default_factory=list)
    items: list = field(default_factory=list)
    air: bool = False
    freed: bool = False
    hp: int = 3
    phase: int = 0
    ending: str = ""

    def move(self, dest):
        if self.trail and self.trail[-1] == dest:
            self.trail.pop()
        else:
            self.trail.append(self.room)
        self.room = dest
        if dest not in self.seen:
            self.seen.append(dest)
        self.phase = 0


def norm(value):
    return " ".join("".join(c for c in unicodedata.normalize("NFD", value.lower())
                            if not unicodedata.combining(c)).split())


def line():
    return "-" * min(68, shutil.get_terminal_size((72, 24)).columns - 1)


def say(message):
    print(textwrap.fill(message, width=max(20, len(line()))))


def show_map(g):
    layout = [
        [None, None, "oficina", None, None],
        [None, None, "placas", None, None],
        ["arena", "limiar", "cruz", "fenda", "forja"],
        [None, None, "gas", None, None],
        [None, None, "celas", None, None],
        [None, None, "cais", None, None],
    ]
    labels = dict(cruz="Poço", placas="Flechas", oficina="Oficina", gas="Duto",
                  celas="Celas", cais="Cais", fenda="Fenda", forja="Forja",
                  limiar="Limiar", arena="Arena")
    print("\n  CARTA DE CRETA     N ^     [@] sua posição\n")
    for i, row in enumerate(layout):
        cells = []
        for key in row:
            label = labels.get(key, "") if key in g.seen else ("?" if key else "")
            if key == g.room:
                label = "@" + label
            cells.append(("[" + label + "]" if label else "").center(10))
        print(("--" if i == 2 else "  ").join(cells).rstrip())
        if i < len(layout) - 1:
            print(" " * 28 + "|")


def save(g):
    data = {"version": 2, "game": asdict(g)}
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=SAVE.parent,
                                         prefix=SAVE.name + ".", delete=False) as f:
            temp = Path(f.name)
            json.dump(data, f, ensure_ascii=False)
        os.replace(temp, SAVE)
    finally:
        if temp and temp.exists():
            temp.unlink()


def load():
    with SAVE.open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or data.get("version") != 2:
        raise ValueError
    state = data["game"]
    if not isinstance(state, dict) or set(state) != set(Game.__dataclass_fields__):
        raise ValueError
    g = Game(**state)
    for seq, allowed in [(g.trail, ROOMS), (g.seen, ROOMS), (g.notes, ROOMS), (g.items, RELICS)]:
        if not isinstance(seq, list) or any(k not in allowed for k in seq):
            raise ValueError
    if (g.room not in ROOMS or g.room not in g.seen or type(g.hp) != int or
            not 1 <= g.hp <= 3 or type(g.phase) != int or not 0 <= g.phase <= 2 or
            type(g.air) != bool or type(g.freed) != bool or g.ending != ""):
        raise ValueError
    return g


FORWARD = dict(placas="norte", gas="sul", fenda="leste", limiar="oeste", celas="sul")
ALIASES = {"n": "norte", "s": "sul", "l": "leste", "o": "oeste", "i": "inventario",
           "m": "mapa", "?": "ajuda", "olhar": "examinar", "abrir": "abrir fenda",
           "fenda": "abrir fenda", "quebrar": "abrir fenda", "interagir com fenda": "abrir fenda",
           "atacar com todas as minhas forcas": "atacar"}
SIGNALS = [
    "O machado sobe reto acima da sua cabeça. Há espaço à sua direita.",
    "Ele abaixa os chifres para uma investida. A armadura tem uma ombreira de bronze.",
    "O machado ficou preso na pedra. Por um instante o flanco está aberto.",
]


def actions(g):
    local = {
        "cruz": "descansar", "placas": "seguir pela borda" if "placas" in g.notes else "",
        "oficina": "girar <disco> <disco> <disco>" if not g.air else "",
        "fenda": "abrir fenda" if "armas" not in g.items else "",
        "forja": "pegar chave" if "chave" not in g.items else "",
        "celas": "abrir grade" if not g.freed else "", "cais": "embarcar",
        "arena": "esquivar / defender / atacar / chamar <nome>",
    }
    return local.get(g.room, "")


def describe(g):
    r = ROOMS[g.room]
    print("\n" + line())
    print(f"  CRETA  /  {r.title.upper()}     VIGOR [{'#' * g.hp}{'.' * (3 - g.hp)}]")
    print(line(), r.art, sep="\n")
    if g.room == "celas" and g.freed:
        say("Os sete pares de pegadas atravessam a grade aberta e descem para o cais.")
    elif g.room == "forja" and "chave" in g.items:
        say("O prego vazio projeta uma sombra sobre as marcas de mãos na bigorna.")
    elif g.room == "fenda" and "luz" in g.items:
        say("A laje aberta repousa contra a parede. Seu pavio ilumina o corredor até a forja.")
    else:
        say(r.entry)
    if g.room == "gas":
        say("O ar corre limpo entre as grades." if g.air else "O gás púrpura cobre o piso.")
    if g.room == "arena":
        say(SIGNALS[g.phase])
    print("\n  Passagens  " + " / ".join(r.exits))
    if actions(g):
        print("  Ações      " + actions(g))
    print("  Consultar  examinar / mapa / diário / ajuda")


def hurt(g, message):
    g.hp -= 1
    say(message + f" Vigor: {g.hp}/3.")
    if g.hp == 0:
        g.ending = "morte"


def travel(g, direction, edge=False):
    dest = ROOMS[g.room].exits.get(direction)
    if not dest:
        say("Sua mão encontra pedra lisa. Confira as passagens com 'sala'.")
        return
    if dest == "oficina" and g.room == "placas" and not (edge or "oficina" in g.seen):
        hurt(g, "A placa afunda. Uma flecha raspa sua costela e você recua até Dimitrios.")
    elif dest == "celas" and g.room == "gas" and not g.air:
        hurt(g, "Uma golfada de gás queima sua garganta. Você volta à grelha.")
    elif dest == "forja" and "luz" not in g.items:
        hurt(g, "Além da fenda seu pé perde o chão. Você se agarra à quina e volta, sangrando.")
    elif dest == "cais" and not g.freed:
        say("A grade trancada separa vocês do cais.")
    else:
        g.move(dest)
        describe(g)


def help_text():
    say("Digite norte, sul, leste, oeste (ou n, s, l, o) para andar. 'Voltar' "
        "refaz seu último passo. 'Seguir' avança em corredores. Examine cada sala "
        "para registrar pistas no diário. As ações locais aparecem em 'sala'.")
    say("Mapa, inventário, diário e examinar não gastam vigor. Na arena, só uma "
        "manobra de combate faz o gigante golpear. Voltar ao poço permite descansar. "
        "Use salvar para gravar, menu para deixar a partida e sair para fechar.")


def act(g, raw):
    cmd = norm(raw)
    cmd = ALIASES.get(cmd, cmd)
    r = ROOMS[g.room]
    if cmd in ("norte", "sul", "leste", "oeste"):
        travel(g, cmd)
    elif cmd == "seguir" and g.room in FORWARD:
        travel(g, FORWARD[g.room])
    elif cmd == "voltar":
        if g.trail:
            travel(g, next(d for d, k in r.exits.items() if k == g.trail[-1]))
        else:
            say("Você está no início do seu rastro.")
    elif cmd == "sala":
        describe(g)
    elif cmd == "examinar":
        if g.room not in g.notes:
            g.notes.append(g.room)
        say(r.clue)
        if actions(g):
            print("  Ações  " + actions(g))
    elif cmd == "mapa":
        show_map(g)
    elif cmd == "inventario":
        print("\n  ALFORJE")
        for key in g.items:
            say("* " + RELICS[key])
        if not g.items:
            say("Um alforje de linho vazio.")
    elif cmd == "diario":
        print("\n  CADERNO DO TRIBUTO")
        if not g.notes:
            say("As páginas esperam. Use examinar para registrar pistas.")
        for key in g.notes:
            say(ROOMS[key].title + " - " + ROOMS[key].clue)
    elif cmd == "descansar" and g.room == "cruz":
        g.hp = 3
        say("Você bebe do copo e lava as feridas na cisterna. Vigor: 3/3.")
    elif cmd in ("borda", "seguir pela borda", "pela borda") and g.room == "placas":
        travel(g, "norte", edge=True)
    elif cmd.startswith("girar") and g.room == "oficina":
        if cmd == "girar sol lua mar":
            g.air = True
            say("A comporta se abre. Uma lufada leva o gás do corredor sul para o mar.")
        else:
            say("Os discos param. A sequência do projeto usa três palavras. Digite girar e os três símbolos em ordem.")
    elif cmd == "abrir fenda" and g.room == "fenda":
        if "armas" not in g.items:
            g.items.extend(["armas", "luz"])
            say("O lacre se parte. Você veste a armadura de Aquiles, empunha a lança "
                "e acende a lamparina. No bronze da lança: 'atacar com todas as minhas forças'.")
        else:
            say("A pedra está aberta. A lamparina ilumina o caminho a leste.")
    elif cmd == "pegar chave" and g.room == "forja":
        if "chave" not in g.items:
            g.items.append("chave")
        say("A chave de fundidor está no seu alforje.")
    elif cmd == "abrir grade" and g.room == "celas":
        if "chave" not in g.items:
            say("A fechadura pede uma chave quadrada.")
        elif g.freed:
            say("A grade já está aberta.")
        else:
            g.freed = True
            g.items.append("fio")
            say("Você gira a chave. Melita entrega a ponta do fio: 'Se achar o "
                "menino da canção, traga ele também.' Os sete seguem para o cais.")
    elif cmd == "embarcar" and g.room == "cais":
        g.ending = "mare"
    elif cmd.startswith("chamar ") and g.room == "arena":
        if cmd != "chamar asterion":
            say("Seus lábios formam um nome. O gigante não o reconhece.")
        elif "fio" not in g.items:
            say("Ele reconhece o nome. Olha para sua mão, procurando um caminho "
                "para fora. Você se lembra da porta com sete riscos, ao sul.")
        else:
            g.ending = "nome"
    elif cmd in ("atacar", "esquivar", "defender") and g.room == "arena":
        if g.phase == 2 and cmd == "atacar" and "armas" in g.items:
            g.ending = "asas"
        elif (g.phase, cmd) == (0, "esquivar") or (g.phase, cmd) == (1, "defender") and "armas" in g.items:
            say("Você sai da linha do golpe." if g.phase == 0 else "O chifre resvala no bronze.")
        else:
            hurt(g, "Sem a lança de Aquiles, você não alcança o flanco." if
                 (g.phase, cmd) == (2, "atacar") else "O gigante acerta você de raspão.")
        if not g.ending:
            g.phase = (g.phase + 1) % len(SIGNALS)
            say(SIGNALS[g.phase])
    elif cmd == "salvar":
        try:
            save(g)
            say("Partida salva. Use continuar no menu para retomar daqui.")
        except OSError as exc:
            say(f"Não foi possível gravar a partida: {exc}")
    elif cmd == "ajuda":
        help_text()
    else:
        say("O comando não cabe aqui. Digite sala para rever as passagens e ações, ou ajuda.")


def play(g):
    describe(g)
    while not g.ending:
        cmd = norm(input("\ncreta > "))
        if cmd in ("menu", "sair"):
            choice = norm(input("Salvar antes de sair? [sim / não / cancelar] > "))
            if choice in ("s", "sim"):
                try:
                    save(g)
                except OSError as exc:
                    say(f"Falha ao salvar: {exc}. A partida continua.")
                    continue
            elif choice not in ("n", "nao"):
                continue
            return cmd
        act(g, cmd)
    print("\n" + line())
    if g.ending == "morte":
        print("                  _|_\n                   |\n                ___|___\n\n  FIM DO TRIBUTO")
        say("A cisterna recebe mais uma gota. Desta vez ninguém ergue o copo. "
            "No menu, continuar retoma sua última gravação, se houver.")
    else:
        title, art, epilogue = ENDINGS[g.ending]
        print(art + "\n  DESFECHO  /  " + title.upper())
        say(epilogue)
    print(f"\n  Salas visitadas {len(g.seen)}/{len(ROOMS)}   |   Pistas {len(g.notes)}/{len(ROOMS)}")
    return "menu"


def main():
    print(BULL, "       O LABIRINTO DO MINOTAURO II", TITLE, sep="\n")
    print("           O FIO SOB A PEDRA\n        A partir do jogo de BlackBoldCat")
    while True:
        print("\n" + line() + "\n  JOGAR    CONTINUAR    AJUDA    SAIR")
        cmd = norm(input("menu > "))
        if cmd == "sair":
            return
        if cmd == "ajuda":
            help_text()
            continue
        if cmd in ("jogar", "reiniciar"):
            g = Game()
            say("Seja bem-vindo, oferenda. No cais de Atenas, Dimitrios prometeu "
                "esperar por você. Agora só resta o copo dele à beira de um poço. "
                "Sob seus pés, alguma coisa enorme arrasta o ferro pela pedra.")
        elif cmd == "continuar":
            try:
                g = load()
            except FileNotFoundError:
                say("Ainda não há uma partida salva.")
                continue
            except (ValueError, KeyError, TypeError, OSError):
                say("Não foi possível ler a gravação. Você pode começar com jogar.")
                continue
        else:
            say("Escolha jogar, continuar, ajuda ou sair.")
            continue
        if play(g) == "sair":
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nO portão se fecha.")
