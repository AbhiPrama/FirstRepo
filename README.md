# Procedural Bio-Sandbox Game

A visually polished, child-friendly simulation built with Pygame. The project features a procedural ecosystem of neon biome creatures, adaptive AI behavior, evolving species, and a stylized day/night world.

## Features

- Procedural creature generation using Fibonacci-based evolutionary tiers
- Custom AI steering for herbivores, predators, and avian units
- Smooth 3D-inspired shading and dynamic background transitions
- Base-building and resource mechanics for higher-tier species
- Playful HUD with simple keyboard controls for modern players

## Controls

- Left-click: spawn a tier 1 creature
- Right-click: spawn a random higher-tier creature
- `N`: toggle day/night mode
- `C`: clear all active critters

## Requirements

- Python 3.10+
- Pygame

## Installation

```bash
python -m pip install pygame
```

## Run

```bash
python main.py
```

## Project Structure

- `main.py` — game loop, rendering, UI, and input handling
- `engine.py` — AI, entity behavior, ecosystem simulation, and evolution logic
- `dna.py` — species registry, DNA traits, and genetic merge behavior
- `species_registry.json` — data-driven species definitions and presets

## Notes

The game is designed for kids and beginners with a colorful neon style, easy interaction, and emergent creature behavior. Add new species by extending the registry and drawing functions.
