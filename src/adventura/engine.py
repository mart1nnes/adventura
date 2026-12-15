import json
import textwrap

from adventura.hra import Hra

class Engine:
    def __init__(self, hra, intro, outro):
        self._hra = hra
        self._intro = intro
        self._outro = outro

    def action(self):
        try:
            commands = input("Čo chceš urobiť?: ").split()
            verb = commands[0]
            noun = commands[1] if len(commands) > 1 else None
            if verb == "help":
                print()
                print("!!!!!!!!!!!! HELP !!!!!!!!!!!!!!!!!!!!")
                print("Do inej miestnosti sa presunieš príkazom go vychod, samotným smerom vychod alebo jeho prvým písmenom v. Hru ukončíš príkazom exit.")
                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!1!!!")
            elif verb == "go":
                self._hra.go(noun)
            elif verb == "exit":
                return "exit"
            else:
                exits = self._hra.active_room().exits
                if verb in exits:
                    self._hra.go(verb)
                elif len(verb) == 1:
                    matching_exits = [direction for direction in exits if direction.startswith(verb)]
                    if len(matching_exits) == 1:
                        self._hra.go(matching_exits[0])
                    else:
                        raise ValueError("Smer nie je jednoznačný alebo neexistuje.")
                else:
                    raise ValueError("Neznámy príkaz.")
        except KeyboardInterrupt as ex:
            return True
        except Exception as ex:
            print()
            print("!!!!!!!!!!!! CHYBA !!!!!!!!!!!!!!!!!!!!")
            print("Nerozumiem príkazu. Ak si nevieš dať rady napíš help")
            print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!11!!")

    def intro(self):
        print(self._intro)
        input("Stlač Enter pre pokračovanie...")

    def game_over(self, msg):
        print()
        print("!!!!!!!!!!!! GAME OVER !!!!!!!!!!!!!!")
        print(msg)
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        print(self._outro)

    def describe(self):
        room = self._hra.active_room()
        player = self._hra.player
        print()
        print("--------------------------------------------------------------------------")
        print("Nachádzaš sa:", room.label)
        print("--------------------------------------------------------------------------")
        print("\n".join(textwrap.wrap(room.desc, width=70)))
        print()
        if len(room.exits) > 0:
            print("Môžeš ísť:", ", ".join(room.exits))
        print("--------------------------------------------------------------------------")

    def play(self):
        self.intro()
        while True:
            self.describe()
            game_over_msg = self._hra.game_over()
            if not game_over_msg:
                should_quit = self.action()
                if should_quit == "exit":
                    print(self._outro)
                    break
                if should_quit:
                    game_over_msg = "Vzdal si to skôr ako si stihol nájsť poklad!"

            if game_over_msg:
                self.game_over(game_over_msg)
                answer = input("Chceš začať novú hru? (áno/nie): ").strip().lower()
                if answer in ("áno", "ano", "a", "yes", "y"):
                    self._hra.reset()
                    self.intro()
                    continue
                break


    @classmethod
    def from_dict(cls, data):
        hra = Hra.from_dict(data)
        return cls(hra, data['intro'], data['outro'])

    @classmethod
    def load_game(cls, json_path):
        with open(json_path, encoding='utf-8') as json_file:
            data = json.load(json_file)
            return Engine.from_dict(data)