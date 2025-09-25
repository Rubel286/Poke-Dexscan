# pokedex_data.py
# This file contains the descriptive data for the Pokédex.
# Adding new Pokémon here will automatically update the app.
POKEDEX_DATA = {
    "Bulbasaur": {
        "description": "Bulbasaur can be seen napping in bright sunlight. There is a seed on its back. By soaking up the sun's rays, the seed grows progressively larger.",
        "type": ["Grass", "Poison"],
        "location": "Found in forests and grasslands. It is a rare Pokémon, often given to new trainers in the Kanto region.",
        "evolutions": ["Ivysaur", "Venusaur"],
        "image_url": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/1.png"
    },
    "Charmander": {
        "description": "The flame that burns at the tip of its tail is an indication of its emotions. The flame wavers when Charmander is enjoying itself. If the Pokémon becomes enraged, the flame burns fiercely.",
        "type": ["Fire"],
        "location": "Prefers hot, mountainous areas. It is another starter Pokémon from the Kanto region.",
        "evolutions": ["Charmeleon", "Charizard"],
        "image_url": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/4.png"
    },
    "Pikachu": {
        "description": "Whenever Pikachu comes across something new, it blasts it with a jolt of electricity. If you come across a blackened berry, it's evidence that this Pokémon mistook the intensity of its charge.",
        "type": ["Electric"],
        "location": "Lives in forests with other Pikachu. It is known to store electricity in its cheeks.",
        "evolutions": ["Raichu"],
        "image_url": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/25.png"
    }
}