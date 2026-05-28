# dna.py
import random
import json
import os

FIB_SEQ = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]

class AnimalDNA:
    def __init__(self, tier, traits=None):
        self.tier = tier
        
        config_path = os.path.join(os.path.dirname(__file__), "species_registry.json")
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                self.registry = json.load(f)
        else:
            self.registry = {}

        tier_str = str(self.tier)
        
        # --- ADVANCED INTELLIGENT EVOLUTIONARY MAPPING ---
        # If the specific tier isn't in the JSON, find the closest mathematical match
        if tier_str in self.registry:
            spec = self.registry[tier_str]
        else:
            available_tiers = [int(k) for k in self.registry.keys()]
            if available_tiers:
                # Find the closest tier key in the registry database
                closest_tier = min(available_tiers, key=lambda x: abs(x - self.tier))
                spec = self.registry[str(closest_tier)]
            else:
                # Absolute emergency hardcoded fallback system template
                spec = {
                    "anatomy": "cyber_lizard",
                    "type": "carnivore",
                    "base_segments": 4,
                    "traits": { "size": 25.0, "speed": 2.2, "aggression": 0.5, "armor": 0.4, "sociability": 0.4 },
                    "name_prefix": "Hybrid"
                }

        self.anatomy = spec["anatomy"]
        self.diet_type = spec["type"]
        base_segments = spec["base_segments"]
        preset_traits = spec["traits"]

        neon_palettes = [
            (255, 0, 128),   # Hot Pink
            (0, 240, 255),   # Cyber Cyan
            (120, 255, 0),   # Acid Lime
            (150, 0, 255),   # Neon Purple
            (255, 100, 0)    # Electric Orange
        ]

        if traits:
            self.traits = traits.copy()
        else:
            self.traits = preset_traits.copy()
            self.traits["color_profile"] = random.choice(neon_palettes)

        self.traits.setdefault("body_segments", base_segments)
        self.traits.setdefault("color_profile", random.choice(neon_palettes))

        # Scale size dynamically based on the exact tier value so higher numbers look larger
        self.traits["size"] = min(65.0, self.traits["size"] * (1.0 + (self.tier * 0.03)))
        self.name = self.generate_procedural_name(spec.get("name_prefix", "Gen"))

    def generate_procedural_name(self, prefix):
        roots = ["strike", "pulse", "fuse", "glitch", "wave", "vortex", "spark", "prime", "blaze"]
        suffixes = ["X", "Zilla", "Core", "Flux", "Ops", "Storm", "Shift", "Maw", "Node"]
        return f"{prefix}_{random.choice(roots)}{random.choice(suffixes)}"

def execute_ai_merge(parent_a, parent_b):
    next_tier = parent_a.tier + parent_b.tier
    child_traits = {}
    
    for trait in ["size", "speed", "aggression", "armor", "sociability"]:
        child_traits[trait] = (parent_a.traits[trait] + parent_b.traits[trait]) / 2

    # Advance genetic capabilities over generations
    child_traits["size"] = min(65.0, child_traits["size"] * 1.12)
    child_traits["speed"] = max(0.8, child_traits["speed"] * 1.02)
    child_traits["aggression"] = min(1.0, child_traits["aggression"])
    child_traits["armor"] = min(1.0, child_traits["armor"])
    child_traits["sociability"] = min(1.0, child_traits["sociability"])
    child_traits["body_segments"] = max(1, int((parent_a.traits["body_segments"] + parent_b.traits["body_segments"]) / 2) + 1)
    
    # Mutate color parameters smoothly while keeping saturation crisp
    child_traits["color_profile"] = (
        max(10, min(255, int((parent_a.traits["color_profile"][0] + parent_b.traits["color_profile"][0])/2 + random.randint(-35, 35)))),
        max(10, min(255, int((parent_a.traits["color_profile"][1] + parent_b.traits["color_profile"][1])/2 + random.randint(-35, 35)))),
        max(10, min(255, int((parent_a.traits["color_profile"][2] + parent_b.traits["color_profile"][2])/2 + random.randint(-35, 35))))
    )
    return AnimalDNA(next_tier, child_traits)