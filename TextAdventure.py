from random import randint


class GameElement:
    def __init__(self, description):
        self.description = description


class Player:
    def __init__(self, name, health=100, defense=0, energy=100):
        self.name = name
        self.health = health
        self.defense = defense
        self.energy = energy
        self.is_alive = True
        self.inventory = []
        self.equipped_weapon = None
        self.equipped_armour = None
        self.location = "base"

    def move(self, direction):
        current = WORLD[self.location]
        if direction in current["exits"]:
            self.location = current["exits"][direction]
            new = WORLD[self.location]
            print(f"\nYou move {direction} to the {new['name']}.")
            print(new["description"])
            self.look()
        else:
            print("You can't go that way.")

    def look(self):
        current = WORLD[self.location]
        enemies = current.get("enemies", [])
        items = current.get("items", [])
        if enemies:
            print(f"⚠  Enemies here: {', '.join(e.description for e in enemies)}")
        if items:
            print(f"Items on the ground: {', '.join(items)}")

    def stat_display(self):
        print(f"\nHealth: {self.health}  |  Defense: {self.defense}  |  Energy: {self.energy}")
        print(f"Location: {WORLD[self.location]['name']}")
        weapon_name = self.equipped_weapon.description if self.equipped_weapon else "None"
        armour_name = self.equipped_armour.description if self.equipped_armour else "None"
        print(f"Weapon: {weapon_name}  |  Armour: {armour_name}")
        inv = [item.description for item in self.inventory] if self.inventory else ["Empty"]
        print(f"Inventory: {', '.join(inv)}")

    def check_status(self):
        if self.health <= 0:
            self.is_alive = False
            print(f"\n{self.name} has died. Game over.")
        elif self.energy <= 0:
            self.is_alive = False
            print(f"\n{self.name} is exhausted and collapses. Game over.")

    def pick_up(self, item_name):
        current = WORLD[self.location]
        if item_name in current["items"]:
            current["items"].remove(item_name)
            # ITEMS stores classes — call it to make a fresh instance
            item_class = ITEMS.get(item_name)
            if item_class:
                item = item_class()
                self.inventory.append(item)
                print(f"You picked up: {item.description}")
                print(f"  Tip: type 'equip {item_name}' to equip it.")
            else:
                print(f"You picked up the {item_name}.")
        else:
            print(f"There's no '{item_name}' here.")

    def equip(self, item_name):
        # Match against item description, case-insensitive
        target = None
        for item in self.inventory:
            if item.description.lower() == item_name.lower():
                target = item
                break

        if not target:
            inv_list = [i.description for i in self.inventory] if self.inventory else ["nothing"]
            print(f"'{item_name}' not found in inventory. You have: {', '.join(inv_list)}")
            return

        if isinstance(target, Weapon):
            if self.equipped_weapon:
                self.inventory.append(self.equipped_weapon)
                print(f"You unequip the {self.equipped_weapon.description}.")
            self.inventory.remove(target)
            self.equipped_weapon = target
            print(f"You equip the {target.description}. (Damage: {target.damage})")

        elif isinstance(target, Armour):
            if self.equipped_armour:
                self.defense -= self.equipped_armour.defense
                self.inventory.append(self.equipped_armour)
                print(f"You unequip the {self.equipped_armour.description}.")
            self.inventory.remove(target)
            self.equipped_armour = target
            self.defense += target.defense
            print(f"You equip the {target.description}. (+{target.defense} Defense, now {self.defense})")

        else:
            print(f"You can't equip the {target.description}.")

    def unequip(self, slot):
        if slot == "weapon":
            if not self.equipped_weapon:
                print("You have no weapon equipped.")
            else:
                self.inventory.append(self.equipped_weapon)
                print(f"You unequip the {self.equipped_weapon.description}.")
                self.equipped_weapon = None
        elif slot == "armour":
            if not self.equipped_armour:
                print("You have no armour equipped.")
            else:
                self.defense -= self.equipped_armour.defense
                self.inventory.append(self.equipped_armour)
                print(f"You unequip the {self.equipped_armour.description}. "
                      f"(-{self.equipped_armour.defense} Defense, now {self.defense})")
                self.equipped_armour = None
        else:
            print("Unequip what slot? Try: unequip weapon  |  unequip armour")

    def attack(self, target_name):
        current = WORLD[self.location]
        enemies = current.get("enemies", [])

        target = None
        for enemy in enemies:
            if enemy.description.lower() == target_name.lower():
                target = enemy
                break

        if not target:
            if enemies:
                names = ", ".join(e.description for e in enemies)
                print(f"No '{target_name}' here. Enemies present: {names}")
            else:
                print("There are no enemies here.")
            return

        # Player attacks
        if self.equipped_weapon:
            base_damage = self.equipped_weapon.damage
            weapon_label = self.equipped_weapon.description
        else:
            base_damage = 5
            weapon_label = "your fists"

        variance = max(1, base_damage // 4)
        damage_dealt = max(0, base_damage + randint(-variance, variance) - target.defense)
        target.health -= damage_dealt
        print(f"\nYou hit the {target.description} with {weapon_label} for {damage_dealt} damage! "
              f"({target.health} HP remaining)")

        if target.health <= 0:
            print(f"You defeated the {target.description}!")
            enemies.remove(target)
            return

        # Enemy strikes back
        enemy_damage = max(0, target.strength - self.defense + randint(-2, 2))
        self.health -= enemy_damage
        shield_text = " (armour absorbed some damage)" if self.defense > 0 else ""
        print(f"The {target.description} hits you for {enemy_damage} damage{shield_text}! "
              f"({self.health} HP remaining)")


class Enemy(GameElement):
    def __init__(self, description, health=100, defense=10, strength=10):
        super().__init__(description)
        self.health = health
        self.defense = defense
        self.strength = strength


class Armour(GameElement):
    def __init__(self, description, defense=0, durability=0):
        super().__init__(description)
        self.defense = defense
        self.durability = durability


class LeatherJerkin(Armour):
    def __init__(self):
        super().__init__("Leather Jerkin", defense=3, durability=30)


class IronChestplate(Armour):
    def __init__(self):
        super().__init__("Iron Chestplate", defense=8, durability=60)


class Weapon(GameElement):
    def __init__(self, description, damage=0, durability=0):
        super().__init__(description)
        self.damage = damage
        self.durability = durability


class Dagger(Weapon):
    def __init__(self):
        super().__init__("Dagger", damage=10, durability=10)


class Crossbow(Weapon):
    def __init__(self):
        super().__init__("Crossbow", damage=15, durability=30)


class BladeOfDespair(Weapon):
    def __init__(self):
        super().__init__("Blade of Despair", damage=50, durability=50)


class FuryHammer(Weapon):
    def __init__(self):
        super().__init__("Fury Hammer", damage=35, durability=40)



WORLD = {
    "base": {
        "name": "MLBB Base",
        "description": "You stand in a concrete terrace. A big turret stands before you. Path leads north to the river.",
        "exits": {"north": "river"},
        "items": ["dagger"],
        "enemies": [],
    },
    "river": {
        "name": "The River",
        "description": "A long running stream. Bushes lie beside you. Paths lead east and west into jungle, south to base.",
        "exits": {"south": "base", "east": "lower jungle", "west": "upper jungle"},
        "items": ["leather jerkin"],
        "enemies": [
            Enemy("Minion", health=20, defense=0, strength=3),
            Enemy("Minion", health=20, defense=0, strength=3),
        ],
    },
    "lower jungle": {
        "name": "Lower Jungle",
        "description": "A secluded bushy area. A circular arena lies ahead.",
        "exits": {"west": "river"},
        "items": ["crossbow", "blade of despair", "iron chestplate"],
        "enemies": [
            Enemy("Thunder Fenrir", health=120, defense=15, strength=20),
        ],
    },
    "upper jungle": {
        "name": "Upper Jungle",
        "description": "A scorched smouldering thicket. The air is thick with heat and ash. Something massive stirs nearby.",
        "exits": {"east": "river"},
        "items": ["fury hammer"],
        "enemies": [
            Enemy("Lava Golem", health=150, defense=20, strength=25),
        ],
    },
}

ITEMS = {
    "dagger":           Dagger,
    "leather jerkin":   LeatherJerkin,
    "crossbow":         Crossbow,
    "blade of despair": BladeOfDespair,
    "fury hammer":      FuryHammer,
    "iron chestplate":  IronChestplate,
}


player_name = input("What's the name of your adventurer? ").strip() or "Adventurer"
player = Player(player_name)

print(f"\nWelcome, {player.name}!")
print(WORLD[player.location]["description"])
player.look()
player.stat_display()

print("\nCommands: move <dir> | take <item> | equip <item> | unequip <weapon/armour> | attack <enemy> | look | stats | quit")

while player.is_alive:
    raw = input("\n> ").lower().split()

    if not raw:
        continue

    command = raw[0]
    args = " ".join(raw[1:])

    if command == "move":
        if not args:
            print("Move where? (e.g. 'move north')")
        else:
            player.move(args)

    elif command == "take":
        if not args:
            print("Take what? (e.g. 'take dagger')")
        else:
            player.pick_up(args)

    elif command == "equip":
        if not args:
            print("Equip what? (e.g. 'equip blade of despair')")
        else:
            player.equip(args)

    elif command == "unequip":
        if not args:
            print("Unequip what? Try: unequip weapon  |  unequip armour")
        else:
            player.unequip(args)

    elif command == "attack":
        if not args:
            print("Attack what? (e.g. 'attack minion')")
        else:
            player.attack(args)

    elif command == "look":
        player.look()

    elif command in ("stats", "s"):
        player.stat_display()

    elif command == "quit":
        print("Farewell, adventurer.")
        break

    else:
        print("Unknown command. Try: move | take | equip | unequip | attack | look | stats | quit")

    player.check_status()