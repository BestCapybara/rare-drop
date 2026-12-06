"""Hand-curated familiarity data for Rare Drop.

FAME values are a rough guess (1-1000) of how readily an average SkyBlock
player would type this answer. They only need to be right *relative to each
other* inside a question: the build script turns them into answer shares and
rarity tiers. Anything not listed here falls back to automatic signals
(vanilla Minecraft names, how often the item is referenced in recipes/drops,
item rarity, name length).

Names are matched after normalisation (case, punctuation, plurals and
"the/of" are ignored), so small spelling differences don't matter. The build
report lists any curated name that matched nothing so typos get caught.
"""

# Words that, on their own, are too generic to identify an answer. Used by the
# "partial answer" autocorrect rule: "shredded" -> "Halberd of the Shredded" is
# allowed because what's left ("halberd") is... not generic, so it is NOT
# allowed; "necron" -> "Necron's Armor" IS allowed because "armor" is generic.
GENERIC_WORDS = """
armor armour set suit helmet chestplate leggings boots hat hood cap mask crown
sword blade dagger katana scythe staff wand rod bow shortbow axe pickaxe drill
hoe shovel spade talisman ring artifact relic accessory pet minion enchantment
enchant reforge stone island npc mayor skill collection scroll orb flare
lantern belt cloak necklace gloves gauntlet bracelet sack bait arrow potion
mob monster creature boss slayer zone area cave mines mine shop merchant
jacket pants oxfords trousers trunks tunic shirt vest coat robes shoes slippers
sandals sneakers galoshes
the of a an and
""".split()

# Alternative names players type. Old names of renamed items belong here too.
ALIASES = {
    # plain Minecraft names people use for SkyBlock's item names
    "Lead": ["leash"],
    "Web": ["cobweb", "cobwebs"],
    "Ink Sac": ["ink"],
    "Snow Golem": ["snowman"],
    "Mooshroom": ["mooshroom cow"],
    # weapons
    "Aspect of the End": ["aote"],
    "Aspect of the Dragons": ["aotd", "aspect of the dragon"],
    "Aspect of the Void": ["aotv"],
    "Aspect of the Jerry": ["aotj"],
    "Halberd of the Shredded": ["axe of the shredded", "aots", "shredded axe"],
    "Raider Sword": ["raider axe"],
    "Mercenary Sword": ["mercenary axe"],
    "Ragnarock": ["ragnarock axe", "ragna"],
    "Daedalus Blade": ["daedalus axe"],
    "Giant's Sword": ["gs", "giants sword", "giant sword"],
    "Flower of Truth": ["fot"],
    "Livid Dagger": ["ld"],
    "Shadow Fury": ["sf"],
    "Spirit Sceptre": ["spirit scepter"],
    "Hyperion": ["hype"],
    "Terminator": ["term"],
    "Juju Shortbow": ["juju"],
    "Wither Cloak Sword": ["wither cloak", "wcs"],
    "Midas' Sword": ["midas sword"],
    "Gyrokinetic Wand": ["gyro", "gyro wand"],
    "Jerry-chine Gun": ["jerry gun", "jerrychine gun", "jerry chine gun"],
    "Bonzo's Staff": ["bonzo staff"],
    "Ice Spray Wand": ["ice spray"],
    "Fire Freeze Staff": ["ffs"],
    "Atomsplit Katana": ["atomsplit"],
    "Vorpal Katana": ["vorpal"],
    "Voidedge Katana": ["voidedge"],
    "Necron's Blade (Unrefined)": ["necron blade", "necrons blade"],
    "Sinseeker Scythe": ["sinseeker"],
    "Runaan's Bow": ["runaans bow", "runaan bow"],
    "Last Breath": ["lb"],
    "Rod of the Sea": ["rots"],
    "Giant Fishing Rod": ["giant rod"],
    "Treecapitator": ["treecap"],
    "Divan's Drill": ["divan drill", "divans"],
    "Pickonimbus 2000": ["pickonimbus"],
    "Plasmaflux Power Orb": ["plasmaflux"],
    "Overflux Power Orb": ["overflux"],
    "Personal Deletor 7000": ["deletor"],
    "Hegemony Artifact": ["hegemony"],
    "Seal of the Family": ["seal of family"],
    # farming tools (renamed hoes)
    "Euclid's Wheat Sickle": ["euclids wheat hoe", "euclid wheat hoe", "wheat hoe", "euclid"],
    "Gauss Carrot Shovel": ["gauss carrot hoe", "carrot hoe", "gauss"],
    "Pythagorean Potato Shovel": ["pythagorean potato hoe", "potato hoe", "pythagorean"],
    "Turing Sugar Cane Cutter": ["turing sugar cane hoe", "sugar cane hoe", "turing"],
    "Newton Nether Wart Cutter": ["newton nether warts hoe", "nether wart hoe", "newton"],
    "Cocoa Chopper": ["coco chopper"],
    # pets
    "Ender Dragon": ["edrag", "ender drag"],
    "Golden Dragon": ["gdrag", "golden drag"],
    "Mithril Golem": ["mith golem"],
    "T-Rex": ["trex", "tyrannosaurus"],
    "Mooshroom Cow": ["mooshroom"],
    # slayers
    "Revenant Horror": ["zombie slayer", "rev", "revenant"],
    "Tarantula Broodfather": ["spider slayer", "tara", "tarantula"],
    "Sven Packmaster": ["wolf slayer", "sven"],
    "Voidgloom Seraph": ["enderman slayer", "voidgloom", "eman slayer"],
    "Inferno Demonlord": ["blaze slayer", "inferno"],
    "Riftstalker Bloodfiend": ["vampire slayer", "riftstalker"],
    # misc
    "Private Island": ["your island", "pi", "island"],
    "The Professor": ["professor"],
    "The Watcher": ["watcher"],
    "Wither King": ["the wither king"],
    "Berserk": ["berserker", "bers"],
    "Higher or Lower": ["blaze puzzle", "blaze"],
    "Quiz": ["trivia"],
    "Tic Tac Toe": ["tictactoe"],
    "Raw Cod": ["raw fish", "cod"],
    "Tropical Fish": ["clownfish"],
    "Melon Slice": ["melon"],
    "Clay Ball": ["clay"],
    "Hard Stone": ["hardstone"],
    "Enchanted Iron Ingot": ["enchanted iron"],
    "Enchanted Gold Ingot": ["enchanted gold"],
    "Armor of Divan": ["divan armor", "divans armor"],
    "Yog Armor": ["armor of yog"],
    "One For All": ["ofa", "one for all"],
    "Ultimate Wise": ["uwise", "ult wise"],
    "Ultimate Jerry": ["ult jerry"],
    "Recombobulator 3000": ["recomb"],
    "Booster Cookie": ["cookie", "booster cookies"],
    "Superior Dragon Armor": ["sup dragon", "superior armor"],
    "Necron's Armor": ["necron armor"],
    "Redstone Dust": ["redstone"],
    "Glowstone Dust": ["glowstone"],
    "Nether Quartz": ["quartz"],
    "Lapis Lazuli": ["lapis"],
    "Nether Wart": ["nether warts", "warts"],
    "Cocoa Beans": ["cocoa"],
    "Jacob's Farming Contest": ["jacob contest", "farming contest", "jacobs contest"],
    "Dark Auction": ["da"],
    "Mythological Ritual": ["diana event", "mythological event"],
    "Cult of the Fallen Star": ["star cult"],
    "Season of Jerry": ["jerry event", "winter event"],
    "New Year Celebration": ["new year", "new years"],
    "Hoppity's Hunt": ["hoppity hunt", "hoppity event", "easter event"],
    "Mithril Powder": ["mithril powder"],
    "Maddox the Slayer": ["maddox"],
    "Tia the Fairy": ["tia"],
    "Pesthunter Phillip": ["phillip"],
    "Trevor": ["trevor the trapper"],
    "Elizabeth": ["liz community shop"],
}
# Odger's trophy fishing armor is "Trophy Hunter Armor" to most players; the items leave out "Trophy".
for _tier in ("Bronze", "Silver", "Gold", "Diamond"):
    for _piece in ("Helmet", "Chestplate", "Leggings", "Boots", "Armor"):
        ALIASES.setdefault(f"{_tier} Hunter {_piece}", []).extend(
            [f"{_tier} Trophy Hunter {_piece}", f"Trophy Hunter {_piece}"])   # no tier: "which one?"

# ---------------------------------------------------------------- familiarity
FAME = {}

FAME["item"] = {
    # --- swords & melee
    "Hyperion": 1000, "Aspect of the End": 950, "Aspect of the Dragons": 600,
    "Aspect of the Void": 450, "Midas' Sword": 450, "Giant's Sword": 450,
    "Livid Dagger": 400, "Shadow Fury": 300, "Spirit Sceptre": 300,
    "Valkyrie": 280, "Astraea": 250, "Scylla": 250, "Emerald Blade": 300,
    "Flower of Truth": 220, "Wither Cloak Sword": 160, "Yeti Sword": 220,
    "Leaping Sword": 180, "Zombie Sword": 160, "Undead Sword": 140,
    "Rogue Sword": 260, "Aspect of the Jerry": 280, "End Sword": 120,
    "Pigman Sword": 160, "Reaper Falchion": 140, "Reaper Scythe": 120,
    "Revenant Falchion": 100, "Halberd of the Shredded": 250,
    "Atomsplit Katana": 250, "Vorpal Katana": 150, "Voidedge Katana": 150,
    "Voidwalker Katana": 120, "Dark Claymore": 220, "Raider Sword": 140,
    "Golem Sword": 120, "Cleaver": 100, "Hunter Knife": 100,
    "Tactician's Sword": 120, "Fancy Sword": 80, "Spider Sword": 100,
    "Shaman Sword": 120, "Pooch Sword": 120, "Ink Wand": 100, "Ember Rod": 120,
    "Midas Staff": 150, "Daedalus Blade": 150, "Ragnarock": 150,
    "Soul Whip": 150, "Frozen Scythe": 130, "Ornate Zombie Sword": 90,
    "Florid Zombie Sword": 80, "Silk-Edge Sword": 60, "Prismarine Blade": 60,
    "Mercenary Sword": 60, "Gyrokinetic Wand": 150, "Ice Spray Wand": 120,
    "Jerry-chine Gun": 150, "Bonzo's Staff": 150, "Fire Freeze Staff": 120,
    "Fire Fury Staff": 80, "Sword of Bad Health": 60, "Edible Mace": 60,
    "Recluse Fang": 60, "Tarantula Fang": 50, "Scorpion Foil": 80,
    "Diamond Sword": 220, "Iron Sword": 130, "Golden Sword": 80,
    "Stone Sword": 90, "Wooden Sword": 110, "Flaming Sword": 60,
    "Sinseeker Scythe": 80, "Enrager": 60, "Blade of the Volcano": 60,
    "Firedust Dagger": 80, "Twilight Dagger": 60, "Pyrochaos Dagger": 50,
    "Deathripper Dagger": 50, "Kindlebane Dagger": 40, "Mawdredge Dagger": 40,
    "Steak Stake": 50, "Giant Cleaver": 60, "Super Cleaver": 50,
    "Hyper Cleaver": 40, "Adaptive Blade": 60, "Necron's Blade (Unrefined)": 90,
    "Aurora Staff": 80, "Conjuring": 40, "Tactician's Murder Weapon": 40,
    "Bone Reaver": 80, "Zombie Knight Sword": 40, "Zombie Soldier Cutlass": 40,
    "Crypt Witherlord Sword": 30, "Dreadlord Sword": 40, "Fel Sword": 40,
    "Void Sword": 40, "Silent Death": 30, "Spirit Sword": 40,
    "Great Spook Sword": 40, "Necromancer Sword": 40, "Squire Sword": 30,
    "Earthen Blade": 30, "Felthorn Reaper": 40, "Giant's Eye Sword": 40,
    "Glacial Scythe": 50, "Sting": 40,
    # --- bows
    "Terminator": 900, "Juju Shortbow": 500, "Bonemerang": 250,
    "Runaan's Bow": 250, "Hurricane Bow": 200, "Last Breath": 150,
    "Ender Bow": 120, "Explosive Bow": 120, "Death Bow": 100, "Magma Bow": 100,
    "Spider Queen's Stinger": 60, "Mosquito Shortbow": 60,
    "Machine Gun Shortbow": 80, "Artisanal Shortbow": 60, "Spirit Bow": 80,
    "Sulphur Bow": 60, "Undead Bow": 80, "Slime Bow": 60, "Prismarine Bow": 60,
    "Savanna Bow": 50, "Decent Bow": 60, "Dragon Shortbow": 80, "Bow": 300,
    "Souls Rebound": 40, "Venom's Touch": 40, "Super Undead Bow": 40,
    "Wither Bow": 40, "Healing Bow": 40, "Stinger Bow": 40, "Stun Bow": 40,
    "Sniper Bow": 40, "End Stone Bow": 40,
    # --- fishing rods
    "Rod of the Sea": 500, "Fishing Rod": 420, "Hellfire Rod": 350,
    "Shredder": 300, "Giant Fishing Rod": 250, "Rod of Legends": 200,
    "Magma Rod": 200, "Inferno Rod": 200, "Yeti Rod": 200, "Phantom Rod": 200,
    "Rod of Champions": 150, "Challenging Rod": 150, "Auger Rod": 150,
    "Ice Rod": 100, "Winter Rod": 100, "Dirt Rod": 100, "Farmer's Rod": 80,
    "Speedster Rod": 80, "Prismarine Rod": 80, "Sponge Rod": 80,
    "Starter Lava Rod": 80, "Chum Rod": 80, "Topaz Rod": 80,
    "Carnival Rod": 30, "Elle's Lava Rod": 20,
    # --- mining
    "Divan's Drill": 400, "Titanium Drill DR-X655": 200,
    "Titanium Drill DR-X555": 120, "Titanium Drill DR-X455": 100,
    "Titanium Drill DR-X355": 120, "Mithril Drill SX-R226": 120,
    "Mithril Drill SX-R326": 80, "Gemstone Drill LT-522": 120,
    "Topaz Drill KGR-12": 100, "Ruby Drill TX-15": 100, "Jasper Drill X": 100,
    "Gemstone Gauntlet": 150, "Pickonimbus 2000": 200, "Stonk": 250,
    "Diamond Pickaxe": 320, "Iron Pickaxe": 160, "Golden Pickaxe": 100,
    "Stone Pickaxe": 110, "Wooden Pickaxe": 130, "Rookie Pickaxe": 100,
    "Mithril Pickaxe": 120, "Refined Mithril Pickaxe": 80,
    "Titanium Pickaxe": 100, "Lapis Pickaxe": 60, "Jungle Pickaxe": 60,
    "Zombie Pickaxe": 60, "Promising Pickaxe": 60,
    # --- foraging / farming tools
    "Treecapitator": 320, "Diamond Axe": 150, "Iron Axe": 80, "Golden Axe": 50,
    "Stone Axe": 60, "Wooden Axe": 90, "Rookie Foraging Axe": 60,
    "Efficient Axe": 60, "Sweet Axe": 60, "Promising Axe": 50,
    "Melon Dicer": 200, "Pumpkin Dicer": 180, "Cactus Knife": 120,
    "Cocoa Chopper": 120, "Fungi Cutter": 120, "Euclid's Wheat Sickle": 150,
    "Gauss Carrot Shovel": 120, "Pythagorean Potato Shovel": 100,
    "Turing Sugar Cane Cutter": 120, "Newton Nether Wart Cutter": 120,
    "Rookie Hoe": 130, "Diamond Hoe": 130, "Iron Hoe": 60, "Golden Hoe": 40,
    "Stone Hoe": 50, "Wooden Hoe": 80,
    # --- deployables / misc gear
    "Plasmaflux Power Orb": 250, "Overflux Power Orb": 200,
    "Mana Flux Power Orb": 150, "Radiant Power Orb": 150, "SOS Flare": 150,
    "Warning Flare": 100, "Alert Flare": 100, "Umberella": 60,
    "Wand of Atonement": 80, "Wand of Healing": 80, "Wand of Mending": 60,
    "Wand of Restoration": 60, "Fire Veil Wand": 100, "Weather Wand": 60,
    "Hollow Wand": 60, "Staff of the Volcano": 60, "Wand of Strength": 40,
    "Personal Compactor 7000": 150, "Personal Deletor 7000": 120,
    "Booster Cookie": 400, "God Potion": 300, "Recombobulator 3000": 300,
    "Hot Potato Book": 300, "Fuming Potato Book": 200, "Kismet Feather": 120,
    # --- equipment
    "Molten Necklace": 250, "Molten Cloak": 250, "Molten Belt": 250, "Molten Bracelet": 250,
    "Thunderbolt Necklace": 150, "Magma Necklace": 120, "Delirium Necklace": 120,
    "Vanquished Magma Necklace": 110, "Vanquished Ghast Cloak": 130, "Vanquished Blaze Belt": 110,
    "Vanquished Glowstone Gauntlet": 110, "Ghast Cloak": 150, "Blaze Belt": 150,
    "Glowstone Gauntlet": 150, "Implosion Belt": 120, "Gauntlet of Contagion": 120,
    "Soulweaver Gloves": 130, "Shadow Assassin Cloak": 150, "Dragonfade Cloak": 80,
    "Annihilation Cloak": 80, "Destruction Cloak": 80, "Ender Cloak": 80, "Ender Belt": 70,
    "Ender Necklace": 70, "Ender Gauntlet": 70, "Frozen Amulet": 90, "Pelt Belt": 90,
    "Adaptive Belt": 70, "Clay Bracelet": 60, "Angler Necklace": 60, "Angler Cloak": 60,
    "Angler Belt": 60, "Angler Bracelet": 60, "Lava Shell Necklace": 80, "Pendant of Divan": 100,
    "Mithril Necklace": 60, "Mithril Cloak": 60, "Mithril Belt": 60, "Mithril Gauntlet": 60,
    "Titanium Necklace": 60, "Titanium Cloak": 60, "Titanium Belt": 60, "Titanium Gauntlet": 60,
    "Dwarven Handwarmers": 70, "Scourge Cloak": 60, "Black Belt": 70, "White Belt": 50,
    "Pesthunter's Necklace": 70, "Pesthunter's Cloak": 70, "Pesthunter's Belt": 70, "Pesthunter's Gloves": 70,
    "Blossom Necklace": 40, "Blossom Cloak": 40, "Blossom Belt": 40, "Blossom Bracelet": 40,
    "Peony Necklace": 35, "Peony Cloak": 35, "Peony Belt": 35, "Peony Bracelet": 35,
    # --- pet items
    "Tier Boost": 300, "Lucky Clover": 200, "Textbook": 150, "Minos Relic": 150,
    "Dwarf Turtle Shelmet": 150, "Crochet Tiger Plushie": 120, "Antique Remedies": 120,
    "Washed-up Souvenir": 100, "Exp Share": 150, "Quick Claw": 120, "Saddle": 120,
    "Gold Claws": 100, "Hardened Scales": 100, "Bubblegum": 100, "Spooky Cupcake": 80,
    "Big Teeth": 80, "Sharpened Claws": 80, "Iron Claws": 80, "Reinforced Scales": 80,
    "Combat Exp Boost": 100, "Mining Exp Boost": 100, "Fishing Exp Boost": 100,
    "Farming Exp Boost": 100, "Foraging Exp Boost": 100, "All Skills Exp Boost": 120,
    "Flying Pig": 70, "Reaper Gem": 60, "Burnt Texts": 60, "Serrated Claws": 60,
    # --- reforge stones
    "Wither Blood": 200, "Dragon Claw": 200, "Precursor Gear": 150, "Dragon Horn": 150,
    "Necromancer's Brooch": 120, "Giant Tooth": 120, "Deep Sea Orb": 100, "Rare Diamond": 100,
    "Jerry Stone": 100, "Lucky Dice": 90, "Spirit Stone": 90, "Rock Candy": 80, "Dragon Scale": 80,
    "Pure Mithril": 80, "Golden Ball": 70, "Warped Stone": 80, "Blessed Fruit": 70,
    "Suspicious Vial": 80, "Optical Lens": 70, "Red Scarf": 60, "Sadan's Brooch": 60,
    "Molten Cube": 60, "Kuudra Mandible": 60, "Ender Monocle": 60, "Midas Jewel": 60,
    "Enchanted Book": 200, "Skyblock Menu": 50,
    # --- accessories
    "Hegemony Artifact": 350, "Wither Artifact": 250, "Seal of the Family": 250,
    "Treasure Artifact": 250, "Speed Talisman": 300, "Zombie Talisman": 250,
    "Farming Talisman": 250, "Bat Artifact": 200, "Ender Artifact": 200,
    "Red Claw Artifact": 200, "Scavenger Talisman": 200,
    "Talisman of Coins": 200, "Wolf Ring": 200, "Experience Artifact": 200,
    "Night Crystal": 180, "Wither Relic": 150, "Crooked Artifact": 150,
    "Spider Artifact": 150, "Speed Ring": 150, "Speed Artifact": 150,
    "Skeleton Talisman": 150, "Tarantula Talisman": 150, "Candy Relic": 150,
    "Day Crystal": 150, "Haste Ring": 150, "Cat Talisman": 150,
    "Bits Talisman": 150, "Pig's Foot": 150, "Pandora's Box": 150,
    "Treasure Talisman": 150, "Lava Talisman": 120, "Fire Talisman": 120,
    "Survivor Cube": 120, "Pocket Espresso Machine": 120, "Master Skull": 120,
    "Potion Affinity Talisman": 120, "Feather Talisman": 120,
    "Intimidation Talisman": 120, "Artifact of Power": 120,
    "Bat Person Talisman": 80, "Red Claw Talisman": 100, "Spider Talisman": 100,
    "Zombie Ring": 100, "Zombie Artifact": 100, "Wolf Talisman": 100,
    "Candy Talisman": 100, "Lynx Talisman": 100, "Cheetah Talisman": 100,
    "Blood God Crest": 100, "Burststopper Artifact": 100,
    "Vaccine Talisman": 100, "Village Affinity Talisman": 100,
    "Mine Affinity Talisman": 100, "Wood Affinity Talisman": 100,
    "Sea Creature Talisman": 100, "Devour Ring": 100, "Hunter Ring": 100,
    "Catacombs Expert Ring": 100, "Titanium Relic": 100, "Scarf's Studies": 100,
    "Piggy Bank": 100, "Mineral Talisman": 80, "Healing Talisman": 80,
    "Magnetic Talisman": 80, "Gravity Talisman": 80, "Shady Ring": 80,
    "Eternal Hoof": 80, "Emerald Ring": 80, "Beastmaster Crest": 80,
    "Abicase": 80, "Rift Prism": 80, "Junk Talisman": 80,
    "Talisman of Power": 80, "Ring of Power": 80, "Relic of Power": 80,
    "Feather Artifact": 80, "Intimidation Artifact": 80, "Ring of Coins": 80,
    "Artifact of Coins": 80, "Tarantula Ring": 80, "Candy Artifact": 80,
    "Wolf Paw": 80, "Hunter Talisman": 80, "Sea Creature Artifact": 80,
    "Tiny Dancer": 60, "Melody's Hair": 60, "Book of Progression": 60,
    "Reaper Orb": 60, "Spiked Atrocity": 60, "Frozen Chicken": 60,
    "Bingo Talisman": 60, "Haste Artifact": 60, "Bait Ring": 60,
    "Nibble Chocolate Stick": 60, "Cracked Piggy Bank": 60,
    "Broken Piggy Bank": 60, "Lucky Hoof": 60, "Emerald Artifact": 60,
    "Draconic Artifact": 60, "Nether Artifact": 60, "Titanium Talisman": 60,
    "Artifact of Control": 60, "Artifact of Space": 60, "Shen's Regalia": 60,
    # --- vanilla-style materials everyone knows
    "Diamond": 400, "Iron Ingot": 300, "Gold Ingot": 300, "Coal": 300,
    "Emerald": 250, "Lapis Lazuli": 200, "Redstone Dust": 200,
    "Cobblestone": 350, "Obsidian": 200, "Ender Pearl": 250, "Blaze Rod": 250,
    "Rotten Flesh": 300, "Bone": 250, "String": 200, "Gunpowder": 200,
    "Wheat": 300, "Carrot": 250, "Potato": 250, "Pumpkin": 200, "Melon": 200,
    "Sugar Cane": 200, "Enchanted Diamond": 250, "Enchanted Iron Ingot": 200,
    "Enchanted Gold Ingot": 200, "Enchanted Ender Pearl": 200, "Summoning Eye": 250,
    "Mithril": 200, "Gemstone": 120, "Wither Essence": 200,
    "Undead Essence": 150, "Dragon Essence": 150,
}

# Armor sets (the build derives set names from the four pieces).
FAME["armorset"] = {
    "Necron's Armor": 900, "Superior Dragon Armor": 800, "Storm's Armor": 700,
    "Goldor's Armor": 500, "Maxor's Armor": 400, "Shadow Assassin Armor": 500,
    "Strong Dragon Armor": 500, "Young Dragon Armor": 450,
    "Wise Dragon Armor": 450, "Unstable Dragon Armor": 400,
    "Old Dragon Armor": 350, "Protector Dragon Armor": 350,
    "Holy Dragon Armor": 250, "Lapis Armor": 500, "Diamond Armor": 350,
    "Iron Armor": 220, "Leather Armor": 160, "Golden Armor": 120,
    "Chainmail Armor": 100, "Tarantula Armor": 300, "Revenant Armor": 250,
    "Mastiff Armor": 250, "Ender Armor": 350, "Golem Armor": 250,
    "Emerald Armor": 250, "Hardened Diamond Armor": 250, "Perfect Armor": 300,
    "Frozen Blaze Armor": 350, "Blaze Armor": 300, "Ember Armor": 150,
    "Magma Lord Armor": 300, "Thunder Armor": 200,
    "Glacite Armor": 300, "Mineral Armor": 150, "Armor of Divan": 400, "Sorrow Armor": 250,
    "Fermento Armor": 300, "Cropie Armor": 200,
    "Squash Armor": 200,
    "Cactus Armor": 150, "Mushroom Armor": 150,
    "Miner Armor": 200, "Goblin Armor": 120, "Crimson Armor": 450,
    "Aurora Armor": 350, "Terror Armor": 350, "Fervor Armor": 250,
    "Hollow Armor": 250, "Final Destination Armor": 400,
    "Shark Scale Armor": 300, "Diver's Armor": 200, "Sponge Armor": 150,
    "Angler Armor": 150, "Salmon Armor": 100, "Heavy Armor": 150,
    "Super Heavy Armor": 100, "Rotten Armor": 120, "Bouncy Armor": 100,
    "Elegant Tuxedo": 250, "Fancy Tuxedo": 150, "Cheap Tuxedo": 120,
    "Adaptive Armor": 250, "Spooky Armor": 100, "Bat Person Armor": 120,
    "Speedster Armor": 120, "Zombie Soldier Armor": 80,
    "Skeleton Grunt Armor": 60, "Armor of the Pack": 120,
    "Snow Suit": 60,
    "Arachne's Armor": 80, "Armor of Magma": 100, "Yog Armor": 120,
    "Flaming Chestplate": 30,
}

FAME["pet"] = {
    "Ender Dragon": 900, "Golden Dragon": 700, "Griffin": 500, "Wolf": 500,
    "Black Cat": 450, "Tiger": 450, "Blue Whale": 400, "Scatha": 400,
    "Lion": 350, "Enderman": 350, "Baby Yeti": 350, "Bal": 350,
    "Mithril Golem": 350, "Elephant": 350, "Jerry": 380, "Rock": 300,
    "Bee": 300, "Rabbit": 300, "Sheep": 300, "Dolphin": 300, "Flying Fish": 300,
    "Phoenix": 300, "Monkey": 300, "Mooshroom Cow": 300, "Silverfish": 250,
    "Parrot": 250, "Squid": 250, "Megalodon": 250, "Spirit": 250,
    "Skeleton Horse": 250, "Tarantula": 250, "Blaze": 250, "Giraffe": 250,
    "Rat": 250, "Ammonite": 200, "Golem": 200, "Spider": 200, "Zombie": 200,
    "Skeleton": 200, "Pigman": 200, "Magma Cube": 200, "Turtle": 200,
    "Ocelot": 200, "Rose Dragon": 200, "Jade Dragon": 200, "Kuudra": 200,
    "Bingo": 200, "Grandma Wolf": 200, "Armadillo": 200, "Wither Skeleton": 200,
    "Bat": 200, "Horse": 150, "Hound": 150, "Ghoul": 150, "Snowman": 150,
    "Slug": 150, "Endermite": 150, "Reindeer": 150, "Guardian": 150,
    "Glacite Golem": 150, "Pig": 150, "Chicken": 150, "Subzero Wisp": 120,
    "T-Rex": 120, "Snail": 120, "Frog": 120, "Jellyfish": 120, "Witch": 120,
    "Mosquito": 100, "Hermit Crab": 100, "Mammoth": 100, "Penguin": 100,
    "Owl": 100, "Precursor Drone": 100, "Eerie": 80, "Crow": 80, "Seal": 80,
    "Sloth": 80, "Goblin": 80, "Hedgehog": 80, "Mole": 80, "Spinosaurus": 80,
    "Orchid Mantis": 60, "Ankylosaurus": 60,
}

FAME["mob"] = {
    "Zombie": 600, "Enderman": 600, "Zealot": 600, "Dragon": 600,
    "Skeleton": 500, "Spider": 500, "Creeper": 450, "Blaze": 450,
    "Ghast": 350, "Magma Cube": 350, "Wolf": 350, "Arachne": 350,
    "Slime": 300, "Wither Skeleton": 300, "Ghost": 300, "Bal": 300,
    "Crypt Ghoul": 300, "Shadow Assassin": 300, "Witch": 250, "Chicken": 250,
    "Cow": 250, "Pig": 250, "Sheep": 250, "Broodmother": 250,
    "Golden Goblin": 250, "Goblin": 250, "Graveyard Zombie": 250,
    "Ashfang": 250, "Bladesoul": 250, "Barbarian Duke X": 250,
    "Minos Inquisitor": 250, "Rabbit": 200, "Squid": 200, "Silverfish": 200,
    "Cave Spider": 200, "Yog": 200, "Automaton": 200, "Lapis Zombie": 200,
    "Redstone Pigman": 200, "Mage Outlaw": 200, "Magma Boss": 200,
    "Vanquisher": 200, "Lost Adventurer": 200, "Angry Archaeologist": 200,
    "Mimic": 200, "Terracotta": 200, "Headless Horseman": 200,
    "Endermite": 150, "Bat": 150, "Zombie Villager": 150, "Mushroom Cow": 150,
    "Golden Ghoul": 150, "Old Wolf": 150, "Emerald Slime": 150,
    "Sneaky Creeper": 150, "Boss Corleone": 150, "End Stone Protector": 150,
    "Minos Champion": 150, "Minos Hunter": 150, "Minotaur": 150,
    "Gaia Construct": 150, "Golden Jerry": 150, "Rat": 150,
    "Treasure Hoarder": 120, "Powder Ghast": 120, "Sludge": 120, "Thyst": 120,
    "King Midas": 120, "Siamese Lynx": 120, "Smoldering Blaze": 100,
    "Miner Zombie": 100, "Miner Skeleton": 100, "Glacite Walker": 100,
    "Flaming Spider": 100, "Obsidian Defender": 100, "Spider Jockey": 100,
    "Matcho": 100, "Skeleton Master": 100, "Skeletor": 100, "Fels": 100,
    "Scary Jerry": 100, "Trick or Treater": 100, "Blue Jerry": 100,
    "Green Jerry": 100, "Purple Jerry": 100, "Beetle": 100, "Cricket": 100,
    "Earthworm": 100, "Fly": 100, "Locust": 100, "Mite": 100, "Mosquito": 100,
    "Moth": 100, "Slug": 100, "Key Guardian": 80, "Star Sentry": 80,
    "Diamond Goblin": 80, "Dasher Spider": 80, "Splitter Spider": 80,
    "Rain Slime": 80, "Arachne's Brood": 80, "Arachne's Keeper": 80,
    "Howling Spirit": 80, "Pack Spirit": 80, "Soul of the Alpha": 80,
    "Voidling Extremist": 80, "Voidling Fanatic": 80, "Wither Spectre": 80,
    "Millennia-Aged Blaze": 80, "Mushroom Bull": 80, "Tank Zombie": 80,
    "Crypt Dreadlord": 80, "Wither Guard": 80, "Withermancer": 80,
    "Phantom Spirit": 80, "Wither Gourd": 80, "Wraith": 80, "Crazy Witch": 80,
    "King Minos": 80, "Field Mouse": 80,
    # bosses (NEU lists these as BOSS files)
    "Necron": 700, "Bonzo": 450, "Livid": 400, "Sadan": 350, "Thorn": 320, "Scarf": 320,
    "The Professor": 300, "Maxor": 280, "Storm": 280, "Goldor": 260,
    "Revenant Horror": 500, "Tarantula Broodfather": 400, "Sven Packmaster": 400,
    "Voidgloom Seraph": 400, "Inferno Demonlord": 300, "Riftstalker Bloodfiend": 200,
    "Superior Ender Dragon": 250, "Strong Ender Dragon": 150, "Young Ender Dragon": 120,
    "Wise Ender Dragon": 120, "Unstable Ender Dragon": 120, "Old Ender Dragon": 100,
    "Protector Ender Dragon": 100, "Leech Supreme": 60, "Bacte": 60, "Sun Gecko": 60,
}

FAME["sea"] = {
    "Squid": 300, "Lord Jawbus": 400, "Thunder": 300, "Yeti": 300,
    "Water Hydra": 250, "Great White Shark": 250, "The Loch Emperor": 200,
    "Sea Emperor": 250, "Reindrake": 200, "Grim Reaper": 200,
    "Sea Walker": 150, "Grinch": 150, "Phantom Fisher": 150,
    "Plhlegblast": 150, "Titanoboa": 150, "Sea Guardian": 120,
    "Deep Sea Protector": 120, "Carrot King": 120, "Werewolf": 120,
    "Sea Archer": 100, "Rider of the Deep": 100, "Sea Witch": 100,
    "Sea Leech": 100, "Guardian Defender": 100, "Night Squid": 100,
    "Frozen Steve": 100, "Frosty": 100, "Scarecrow": 100, "Tiger Shark": 100,
    "Taurus": 100, "Lava Blaze": 100, "Lava Pigman": 100, "Water Worm": 100,
    "Alligator": 100, "Nightmare": 80, "Nurse Shark": 80, "Blue Shark": 80,
    "Agarimoo": 80, "Magma Slug": 80, "Moogma": 80, "Lava Leech": 80,
    "Pyroclastic Worm": 80, "Lava Flame": 80, "Fire Eel": 80,
    "Flaming Worm": 80, "Poisoned Water Worm": 80, "Abyssal Miner": 80,
    "Blue Ringed Octopus": 80, "Catfish": 80, "Nessie": 80,
    "Nutcracker": 60, "Oasis Sheep": 60, "Oasis Rabbit": 60,
    "Fiery Scuttler": 60, "Ragnarok": 60, "Frog Man": 60, "Trash Gobbler": 60,
    "Dumpster Diver": 60, "Banshee": 60, "Bayou Sludge": 60,
    "Snapping Turtle": 60, "Fried Chicken": 60, "Fireproof Witch": 60,
    "Manta Ray": 60, "Wiki Tiki": 60,
}

# Slayer and boss drops everyone knows: the tokens, and the drops people grind for.
FAME["item"].update({
    "Revenant Flesh": 220, "Tarantula Web": 220, "Wolf Tooth": 220, "Null Sphere": 200,
    "Scythe Blade": 200, "Overflux Capacitor": 200, "Judgement Core": 200, "Necron's Handle": 320,
    "Warden Heart": 170, "Shard of the Shredded": 150, "Digested Mosquito": 150, "Red Claw Egg": 130,
    "Etherwarp Merger": 140, "Radioactive Vial": 180, "Implosion": 200, "Shadow Warp": 170,
    "Wither Shield": 170, "Auto Recombobulator 3000": 140, "Shriveled Wasp": 110, "Grizzly Bait": 100,
    "Hamster Wheel": 100, "Revenant Viscera": 100, "Foul Flesh": 90, "Null Atom": 80,
    "Transmission Tuner": 80, "Wither Catalyst": 110, "Magma Lord Fragment": 110, "Derelict Ashe": 180,
})

FAME["npc"] = {
    "Maddox the Slayer": 400, "Jacob": 350, "Elizabeth": 300, "Anita": 300,
    "Mort": 300, "Tia the Fairy": 250, "Kat": 250, "Blacksmith": 250,
    "George": 200, "Malik": 200, "Ophelia": 200, "Hoppity": 200,
    "Trevor": 200, "Taylor": 150, "Bea": 150, "Rosetta": 150, "Maxwell": 150,
    "Jake": 150,   # Farming Islands: Beth's questline and the golden ball hunt
    "Fetchur": 150, "Puzzler": 150, "Elle": 150, "Pesthunter Phillip": 150,
    "Melody": 120, "Smithmonger": 120, "Librarian": 120, "Alchemist": 120,
    "Farm Merchant": 120, "Weaponsmith": 120, "Seymour": 120,
    "Kuudra Gatekeeper": 120, "Fear Mongerer": 120, "Croesus": 120,
    "Minikloon": 120, "Mine Merchant": 100, "Combat Merchant": 100,
    "Lumber Merchant": 100, "Bartender": 100, "Bingo": 100, "Marco": 100,
    "Wizard": 100, "Zog": 100, "Jax": 100, "St. Jerry": 100,
    "Fishing Merchant": 80, "Carpenter": 80, "Wool Weaver": 80, "Builder": 80,
    "Oringo": 80, "Lumber Jack": 80, "Madame Eleanor Q. Goldsworth III": 80,
    "Sirius": 80, "Fisherman": 80, "Baker": 80, "Rhys": 80, "Odger": 80,
    "Porhtal": 80, "Curator": 60, "Mad Redstone Engineer": 60, "Farmer": 60,
    "Lonely Philosopher": 60, "Queen Mismyla": 60, "Lazy Miner": 60,
    "Lift Operator": 60, "Junker Joel": 60, "Tony": 60, "Einary": 60,
    "Archaeologist": 60, "Rick": 60, "Charlie": 60, "Bruuh": 60, "Guildford": 60,
    "Barry": 60, "Jerry": 60, "Gemma": 40, "Rusty": 40, "Gold Forger": 40,
    "Shania": 40, "Liz": 40, "Lukas the Aquarist": 40, "Vincent": 40,
    "Shifty": 40, "Doug": 40, "Captain Baha": 40, "Jacobus": 40,
    "Lucius": 40, "Old Man Garry": 40, "Royal Resident": 40,
    "Banker Broadjaw": 40, "Gwendolyn": 40, "Aranya": 40, "Pablo": 40,
    "Gary": 40, "Frosty": 40, "Pearl Dealer": 40, "Vanessa": 40,
    "Old Shaman Nyko": 40, "Joyful Viking": 40, "Melancholic Viking": 40,
    "Adventurer Saul": 40, "Grandma Wolf": 40, "Banker Barry": 40,
    "Mage Emissary": 40, "Barbarian Emissary": 40, "Chief Scorn": 40,
}

FAME["mayor"] = {
    "Paul": 400, "Diana": 400, "Aatrox": 300, "Cole": 300, "Finnegan": 300,
    "Foxy": 300, "Diaz": 250, "Marina": 250, "Derpy": 350, "Jerry": 350,
    "Scorpius": 250, "Barry": 150, "Dante": 150,
}

FAME["enchant"] = {
    "Sharpness": 600, "Protection": 500, "Efficiency": 450, "Fortune": 400,
    "Growth": 300, "Looting": 300, "Power": 300, "Ultimate Wise": 300,
    "Smite": 250, "Critical": 250, "Fire Aspect": 250, "Silk Touch": 250,
    "Chimera": 250, "Bane of Arthropods": 200, "Giant Killer": 200,
    "Ender Slayer": 200, "Life Steal": 200, "Knockback": 200, "Soul Eater": 200,
    "One For All": 200, "Wisdom": 200, "Legion": 200, "First Strike": 150,
    "Punch": 150, "Flame": 150, "Infinite Quiver": 150, "Overload": 150,
    "Thorns": 150, "Feather Falling": 150, "Smelting Touch": 150,
    "Last Stand": 150, "Fatal Tempo": 150, "Ultimate Jerry": 160,
    "Depth Strider": 120, "Respiration": 120, "Aqua Affinity": 120,
    "Luck of the Sea": 120, "Lure": 120, "Compact": 120, "Cultivating": 120,
    "Duplex": 120, "The One": 120, "Replenish": 100, "Bank": 100,
    "Angler": 80, "Expertise": 80, "Execute": 80, "Thunderlord": 80,
    "Scavenger": 80, "Experience": 80, "Snipe": 80, "Piercing": 80,
    "Combo": 80, "Inferno": 80, "Rend": 80, "Swarm": 80,
}

FAME["reforge"] = {
    "Fabled": 300, "Withered": 300, "Ancient": 250, "Heroic": 250,
    "Spiritual": 200, "Necrotic": 200, "Renowned": 200, "Fierce": 200,
    "Legendary": 200, "Spicy": 200, "Precise": 150, "Giant": 150, "Sharp": 150,
    "Epic": 150, "Suspicious": 150, "Rapid": 150, "Wise": 150, "Jerry's": 130,
    "Gilded": 120, "Warped": 120, "Unreal": 120, "Pure": 120, "Titanic": 120,
    "Fleet": 120, "Blessed": 120, "Dirty": 100, "Fast": 100, "Deadly": 100,
    "Heavy": 100, "Light": 100, "Mythic": 100, "Smart": 100, "Perfect": 100,
    "Loving": 100, "Auspicious": 100, "Bountiful": 100, "Fair": 80,
    "Gentle": 80, "Odd": 80, "Fanged": 80, "Hasty": 80, "Fine": 80,
    "Grand": 80, "Clean": 80, "Empowered": 80, "Ridiculous": 80,
    "Submerged": 80, "Fruitful": 80,
}

FAME["collection"] = {
    "Wheat": 400, "Carrot": 300, "Potato": 300, "Pumpkin": 250,
    "Melon Slice": 250, "Sugar Cane": 250, "Nether Wart": 250,
    "Cocoa Beans": 200, "Cactus": 200, "Mushroom": 200, "Seeds": 100,
    "Raw Chicken": 120, "Feather": 100, "Leather": 120, "Raw Porkchop": 120,
    "Raw Mutton": 80, "Raw Rabbit": 80, "Cobblestone": 500, "Diamond": 400,
    "Coal": 300, "Iron Ingot": 300, "Gold Ingot": 300, "Emerald": 250,
    "Mithril": 250, "Lapis Lazuli": 200, "Redstone Dust": 200, "Obsidian": 200,
    "Gemstone": 200, "End Stone": 150, "Nether Quartz": 120,
    "Glowstone Dust": 120, "Ice": 120, "Hard Stone": 120, "Gravel": 100,
    "Sand": 100, "Netherrack": 80, "Glacite": 80, "Rotten Flesh": 300,
    "Bone": 250, "Ender Pearl": 250, "Blaze Rod": 250, "String": 200,
    "Gunpowder": 200, "Spider Eye": 150, "Magma Cream": 150, "Ghast Tear": 120,
    "Slimeball": 120, "Oak Log": 300, "Spruce Log": 200, "Birch Log": 200,
    "Dark Oak Log": 200, "Jungle Log": 200, "Acacia Log": 150,
    "Raw Cod": 300, "Raw Salmon": 200, "Pufferfish": 150, "Sponge": 150,
    "Clay Ball": 150, "Tropical Fish": 120, "Prismarine Shard": 120,
    "Ink Sac": 120, "Lily Pad": 120, "Prismarine Crystals": 100,
    "Magmafish": 80,
}

FAME["skill"] = {
    "Combat": 500, "Mining": 450, "Farming": 450, "Foraging": 350,
    "Fishing": 350, "Enchanting": 300, "Alchemy": 250, "Taming": 250,
    "Carpentry": 150, "Runecrafting": 120, "Social": 100, "Hunting": 120,
}

FAME["island"] = {
    "Hub": 600, "Private Island": 400, "The End": 300, "Dwarven Mines": 300,
    "The Garden": 250, "Crimson Isle": 250, "Crystal Hollows": 250,
    "Spider's Den": 250, "Dungeon Hub": 250, "The Park": 200, "Rift": 200,
    "The Rift": 200, "Deep Caverns": 150, "Gold Mine": 150,
    "The Farming Islands": 150, "Jerry's Workshop": 150, "Catacombs": 200,
    "Kuudra's Hollow": 80, "Glacite Mineshafts": 60, "Glacite Tunnels": 60,
    "Backwater Bayou": 50,
}

FAME["area"] = {
    "Village": 300, "Graveyard": 250, "Coal Mine": 200, "Farm": 150,
    "Mountain": 120, "Forest": 120, "Ruins": 120, "Wilderness": 100,
    "Colosseum": 80, "Bazaar Alley": 120, "Auction House": 120, "Bank": 100,
    "Wizard Tower": 100, "Community Center": 120, "Library": 80,
    "Fisherman's Hut": 60, "High Level": 60, "Dragon's Nest": 200,
    "Void Sepulture": 120, "Zealot Bruiser Hideout": 80, "Spider Mound": 120,
    "Arachne's Sanctuary": 100, "Arachne's Burrow": 80, "Royal Palace": 150,
    "Forge": 150, "The Forge": 150, "Cliffside Veins": 80, "Rampart's Quarry": 80,
    "Upper Mines": 80, "Lava Springs": 80, "Far Reserve": 60,
    "Goblin Burrows": 80, "Great Ice Wall": 80, "Royal Mines": 60,
    "Divan's Gateway": 60, "Jungle": 150, "Mithril Deposits": 150,
    "Goblin Holdout": 150, "Precursor Remnants": 150, "Magma Fields": 150,
    "Crystal Nucleus": 150, "Fairy Grotto": 60, "Khazad-dûm": 60,
    "Mines of Divan": 120, "Lost Precursor City": 100, "Jungle Temple": 100,
    "Goblin Queen's Den": 60, "Dragon's Lair": 60, "Wyld Woods": 100,
    "Black Lagoon": 80, "West Village": 80, "Dreadfarm": 60,
    "Village Plaza": 60, "Living Cave": 60, "Colosseum (Rift)": 40,
    "Stillgore Château": 60, "Mountaintop": 40, "Dragontail": 120,
    "Scarleton": 120, "Stronghold": 80, "Smoldering Tomb": 80,
    "Burning Desert": 100, "Blazing Volcano": 100, "The Wasteland": 60,
    "Barn": 150, "Mushroom Desert": 120, "Birch Park": 120,
    "Spruce Woods": 80, "Dark Thicket": 80, "Savanna Woodland": 80,
    "Jungle Island": 80, "Howling Cave": 80, "Gunpowder Mines": 100,
    "Lapis Quarry": 100, "Pigmen's Den": 80, "Slimehill": 80,
    "Diamond Reserve": 100, "Obsidian Sanctuary": 100,
}

FAME["minion"] = {
    "Snow Minion": 300, "Clay Minion": 250, "Cobblestone Minion": 300, "Slime Minion": 220,
    "Magma Cube Minion": 220, "Tarantula Minion": 220, "Revenant Minion": 220, "Enderman Minion": 200,
    "Diamond Minion": 200, "Voidling Minion": 180, "Inferno Minion": 180, "Flower Minion": 150,
    "Fishing Minion": 150, "Wheat Minion": 200, "Sugar Cane Minion": 180, "Coal Minion": 180,
    "Iron Minion": 180, "Gold Minion": 150, "Zombie Minion": 200, "Skeleton Minion": 180,
    "Spider Minion": 160, "Creeper Minion": 150, "Blaze Minion": 160, "Ghast Minion": 120,
    "Pumpkin Minion": 150, "Melon Minion": 150, "Carrot Minion": 150, "Potato Minion": 150,
    "Chicken Minion": 130, "Cow Minion": 130, "Pig Minion": 120, "Sheep Minion": 120,
    "Rabbit Minion": 100, "Cactus Minion": 120, "Mushroom Minion": 100, "Nether Wart Minion": 120,
    "Cocoa Beans Minion": 100, "Oak Minion": 150, "Birch Minion": 100, "Spruce Minion": 100,
    "Dark Oak Minion": 100, "Jungle Minion": 100, "Acacia Minion": 90, "Lapis Minion": 130,
    "Redstone Minion": 120, "Emerald Minion": 120, "Obsidian Minion": 120, "Glowstone Minion": 100,
    "Quartz Minion": 100, "Mithril Minion": 120, "Hard Stone Minion": 120, "End Stone Minion": 100,
    "Ice Minion": 100, "Sand Minion": 90, "Gravel Minion": 80, "Cave Spider Minion": 80,
    "Lily Pad Minion": 60, "Red Sand Minion": 60, "Mycelium Minion": 60, "Sunflower Minion": 60,
    "Vampire Minion": 70,
}

FAME["perk"] = {
    "Mining Speed": 250, "Mining Fortune": 250, "Pickobulus": 220, "Mining Speed Boost": 220,
    "Maniac Miner": 160, "Gemstone Infusion": 150, "Sky Mall": 160, "Powder Buff": 120,
    "Core of the Mountain": 150, "Efficient Miner": 120, "Professional": 120, "Mole": 140,
    "Great Explorer": 110, "Quick Forge": 130, "Titanium Insanium": 110, "Lonesome Miner": 100,
    "Precision Mining": 90, "Seasoned Mineman": 90, "Front Loaded": 80, "Daily Powder": 80,
    "Luck of the Cave": 80, "Fortunate Mineman": 70, "Speedy Mineman": 70, "Steady Hand": 70,
    "Strong Arm": 70, "Crystalline": 60, "Peak of the Mountain": 100,
    "Foraging Fortune": 120, "Sweep": 110, "Center of the Forest": 90, "Axe Toss": 70,
}

FAME["potion"] = {
    "Speed": 300, "Strength": 300, "Critical": 200, "Healing": 200, "Regeneration": 160, "Mana": 150,
    "Haste": 150, "Night Vision": 150, "Jump Boost": 150, "Fire Resistance": 150, "Spelunker": 120,
    "Water Breathing": 120, "Invisibility": 120, "Poison": 120, "Magic Find": 120, "God": 150,
    "Pet Luck": 100, "Archery": 100, "Adrenaline": 100, "True Resistance": 100, "Resistance": 100,
    "Experience": 100, "Absorption": 100, "Agility": 80, "Dodge": 80, "Stun": 80, "Rabbit": 80,
    "Burning": 80, "Venomous": 80, "Knockback": 80, "Weakness": 80, "Slowness": 80, "Wounded": 60,
    "Blindness": 60, "Cold Resistance": 60, "Spirit": 60, "Dungeon": 60,
}

FAME["misc"] = {}

# Answers that *feel* obscure but that lots of players reach for. They score
# the 15-point LOWBALLED tier instead of RARE DROP / VERY RARE.
TRAPS = {
    "item": {"Rogue Sword", "Aspect of the Jerry", "Pig's Foot", "Bat Person Talisman"},
    "pet": {"Jerry", "Rock"},
    "mayor": {"Derpy", "Jerry"},
    "enchant": {"Ultimate Jerry"},
    "reforge": {"Jerry's"},
    "npc": {"Minikloon", "Jerry"},
    "mob": {"Golden Jerry", "Mimic"},
    "sea": {"Squid"},
}

# Plain Minecraft names everybody knows (boost for answers that use them).
VANILLA_PHRASES = {p.strip() for p in """
zombie|skeleton|spider|creeper|enderman|blaze|ghast|slime|witch|wolf|chicken|cow|pig|sheep|rabbit|squid|silverfish|endermite|bat|guardian|horse|ocelot|villager|snow golem|iron golem|wither skeleton|cave spider|magma cube|diamond|emerald|coal|iron ingot|gold ingot|redstone|lapis lazuli|quartz|obsidian|glowstone|cobblestone|stone|sand|gravel|ice|snowball|clay|wheat|carrot|potato|pumpkin|melon|sugar cane|cactus|cocoa beans|nether wart|mushroom|seeds|feather|leather|bone|string|gunpowder|rotten flesh|spider eye|ender pearl|blaze rod|ghast tear|slimeball|magma cream|ink sac|lily pad|sponge|raw fish|raw salmon|pufferfish|clownfish|prismarine shard|oak log|birch log|spruce log|jungle log|acacia log|dark oak log|diamond sword|iron sword|golden sword|stone sword|wooden sword|bow|fishing rod|diamond pickaxe|iron pickaxe|golden pickaxe|stone pickaxe|wooden pickaxe|diamond axe|iron axe|golden axe|stone axe|wooden axe|diamond hoe|iron hoe|golden hoe|stone hoe|wooden hoe|shears|diamond helmet|diamond chestplate|diamond leggings|diamond boots|iron helmet|iron chestplate|iron leggings|iron boots|leather helmet|leather tunic|leather pants|leather boots|golden helmet|golden chestplate|golden leggings|golden boots|chainmail helmet|chainmail chestplate|chainmail leggings|chainmail boots|mushroom cow|zombie villager|raw cod|raw porkchop|raw mutton|raw rabbit|raw chicken|tropical fish|prismarine crystals|glowstone dust|redstone dust|nether quartz|end stone|netherrack|red sand|melon slice|cod|salmon
""".replace("\n", "").split("|")}


# ---------------------------------------------------------------- extra tables
# Rough familiarity for lists whose answers would otherwise all tie.

FAME["trophy"] = {
    "Golden Fish": 400, "Lavahorse": 230, "Obfuscated 1": 220, "Karate Fish": 200, "Flyfish": 200,
    "Moldfin": 180, "Steaming-Hot Flounder": 180, "Slugfish": 170, "Gusher": 160, "Blobfish": 160,
    "Soul Fish": 160, "Skeleton Fish": 150, "Mana Ray": 150, "Vanille": 140, "Volcanic Stonefish": 140,
    "Sulphur Skitter": 130, "Obfuscated 2": 120, "Obfuscated 3": 110,
}

FAME["power"] = {
    "Bloody": 250, "Silky": 200, "Itchy": 180, "Sighted": 170, "Warrior": 160, "Scorching": 150,
    "Commando": 150, "Mythical": 150, "Protected": 140, "Healthy": 140, "Pretty": 130, "Shaded": 130,
    "Strong": 130, "Disciplined": 120, "Hurtful": 120, "Ominous": 120, "Demonic": 110, "Fortuitous": 110,
    "Forceful": 110, "Inspired": 110, "Prepared": 110, "Simple": 110, "Sweet": 100, "Pleasant": 100,
    "Slender": 100, "Bizarre": 100, "Adept": 100, "Bubba": 100, "Buttery": 90, "Crumbly": 90,
    "Frozen": 90, "Sanguisuge": 80,
}

FAME["mob"].update({
    # Kuudra
    "Kuudra Follower": 220, "Dropship": 150, "Kuudra Berserker": 150, "Kuudra Knocker": 140,
    "Kuudra Slasher": 120, "Kuudra Landmine": 120, "Magma Follower": 110, "Wither Sentry": 100,
    "Blazing Golem": 90, "Explosive Imp": 80, "Wandering Blaze": 80, "Inferno Magma Cube": 70, "Blight": 60,
    # slayer minibosses
    "Revenant Sycophant": 200, "Revenant Champion": 180, "Deformed Revenant": 170, "Sven Alpha": 160,
    "Tarantula Vermin": 140, "Tarantula Beast": 140, "Mutant Tarantula": 140, "Pack Enforcer": 140,
    "Sven Follower": 140, "Voidling Devotee": 140, "Voidcrazed Maniac": 140, "Voidling Radical": 130,
    "Atoned Champion": 130, "Atoned Revenant": 130, "Flare Demon": 120, "Kindleheart Demon": 120,
    "Burningsoul Demon": 120, "Primordial Jockey": 60, "Primordial Viscount": 60,
})

FAME["reforge"].update({
    # axe
    "Toil": 150, "Lumberjack's": 140, "Double-Bit": 140, "Moil": 130, "Great": 120, "Rugged": 120,
    "Lush": 110, "Moonglade": 90,
    # equipment
    "Fortified": 140, "Waxed": 140, "Glistening": 130, "Strengthened": 130, "Royal": 130, "Squeaky": 120,
    "Blood-Soaked": 120, "Snowy": 110, "Rooted": 110, "Blooming": 110, "Menacing": 110, "Bloodshot": 100,
    "Honored": 100, "Stained": 90, "Hefty": 90, "Soft": 90, "Lunar": 90, "Brilliant": 90, "Colossal": 80,
    "Astute": 80, "Blazing": 80, "Blended": 70, "Marshy": 70, "Thorny": 70,
})

FAME["collection"].update({
    "Wilted Berberis": 200, "Living Metal Heart": 150, "Caducous Stem": 150, "Agaricus Cap": 150,
    "Hemovibe": 130, "Half-Eaten Carrot": 120, "Timite": 120,
})

FAME["area"].update({
    "Crystal Nucleus": 260, "Jungle": 220, "Goblin Holdout": 210, "Magma Fields": 190,
    "Mithril Deposits": 190, "Precursor Remnants": 170,
    "Mount Jerry": 160, "Jerry Pond": 150, "Einary's Emporium": 140, "Glacial Cave": 140, "Hot Springs": 100,
    "Gary's Shack": 80, "Terry's Shack": 80, "Reflective Pond": 70, "Sunken Jerry Pond": 70,
})
