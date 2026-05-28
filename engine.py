# engine.py
import math
import random
from dataclasses import dataclass, field
from dna import AnimalDNA, execute_ai_merge, FIB_SEQ

HISTORY_LENGTH = 40
DAY_NIGHT_CYCLE = 1200
FLORA_SPAWN_CHANCE = 0.05
MAX_FLORA = 25
OUTPOST_DISTANCE_SHORT = 65
OUTPOST_DISTANCE_LONG = 105
MAX_OUTPOSTS = 12

@dataclass
class StructuralBuilding:
    x: float
    y: float
    b_type: str
    color: tuple
    height: int = field(init=False)
    radius: int = field(init=False)

    def __post_init__(self):
        self.height = 38 if self.b_type == "tower" else 20
        self.radius = 14 if self.b_type == "tower" else 10

@dataclass
class HomeBase:
    x: float
    y: float
    tier: int
    color: tuple
    resource_reserve: float = 0.0
    radius: int = 24
    outposts: list = field(default_factory=list)

    def build_next_module(self):
        num_outposts = len(self.outposts)
        angle = (num_outposts * 45) * (math.pi / 180)
        dist = OUTPOST_DISTANCE_SHORT if num_outposts < 8 else OUTPOST_DISTANCE_LONG
        bx = self.x + math.cos(angle) * dist
        by = self.y + math.sin(angle) * dist
        b_type = "tower" if num_outposts % 2 == 0 else "wall"
        self.outposts.append(StructuralBuilding(bx, by, b_type, self.color))

@dataclass
class VegetationPatch:
    x: float
    y: float
    nutrition: float = 30.0
    radius: int = 8

class InstanceAnimal:
    def __init__(self, x, y, dna):
        self.x = x
        self.y = y
        self.dna = dna
        self.energy = 100.0
        
        angle = random.uniform(0, 2 * math.pi)
        self.vx = math.cos(angle) * self.dna.traits["speed"]
        self.vy = math.sin(angle) * self.dna.traits["speed"]
        
        self.history = [(x, y)] * 40
        self.anim_tick = random.uniform(0, 100)
        self.collision_streak = 0
        self.escape_timer = 0

    def update_ai_behavior(self, width, height, flora_list, population, bases):
        self.energy -= 0.05
        self.anim_tick += 0.15

        if self.escape_timer > 0:
            self.escape_timer -= 1
        else:
            goal_dx, goal_dy = self._choose_goal_direction(flora_list, population)
            flock_dx, flock_dy = self._social_vector(population)
            home_dx, home_dy = self._base_attraction(bases)

            sociability = self.dna.traits["sociability"]
            self.vx += (goal_dx * (1.0 - sociability) + flock_dx * sociability + home_dx * 0.3) * 0.35
            self.vy += (goal_dy * (1.0 - sociability) + flock_dy * sociability + home_dy * 0.3) * 0.35

        self._clamp_speed()
        self._apply_movement()

        if self.dna.diet_type != "avian":
            self._handle_structure_collisions(bases)

        self._enforce_bounds(width, height)

    def _choose_goal_direction(self, flora_list, population):
        target_x = 0.0
        target_y = 0.0
        best_dist = float("inf")

        if self.dna.diet_type == "herbivore":
            for plant in flora_list:
                dist = math.hypot(self.x - plant.x, self.y - plant.y)
                if dist < best_dist:
                    best_dist = dist
                    target_x, target_y = plant.x - self.x, plant.y - self.y
        else:
            for prey in population:
                if prey is self or prey.dna.tier >= self.dna.tier:
                    continue
                dist = math.hypot(self.x - prey.x, self.y - prey.y)
                if dist < best_dist:
                    best_dist = dist
                    target_x, target_y = prey.x - self.x, prey.y - self.y

        if best_dist > 0 and best_dist != float("inf"):
            return target_x / best_dist, target_y / best_dist
        return 0.0, 0.0

    def _social_vector(self, population):
        force_x = 0.0
        force_y = 0.0
        avg_x = 0.0
        avg_y = 0.0
        friend_count = 0

        for peer in population:
            if peer is self or peer.dna.tier != self.dna.tier:
                continue
            d = math.hypot(self.x - peer.x, self.y - peer.y)
            if d < 180:
                avg_x += peer.x
                avg_y += peer.y
                friend_count += 1
                if d < 35 and d > 0:
                    force_x -= (peer.x - self.x)
                    force_y -= (peer.y - self.y)

        if friend_count > 0:
            avg_x /= friend_count
            avg_y /= friend_count
            force_x += (avg_x - self.x) * 0.05
            force_y += (avg_y - self.y) * 0.05

        dist = math.hypot(force_x, force_y)
        if dist > 0:
            return force_x / dist, force_y / dist
        return 0.0, 0.0

    def _base_attraction(self, bases):
        for base in bases:
            if base.tier != self.dna.tier:
                continue
            dx = base.x - self.x
            dy = base.y - self.y
            dist = math.hypot(dx, dy)
            if dist > 0:
                return dx / dist, dy / dist
        return 0.0, 0.0

    def _clamp_speed(self):
        speed = math.hypot(self.vx, self.vy)
        max_speed = self.dna.traits["speed"]
        if speed > max_speed and speed > 0:
            scale = max_speed / speed
            self.vx *= scale
            self.vy *= scale

    def _apply_movement(self):
        self.x += self.vx
        self.y += self.vy
        self.history.append((self.x, self.y))
        if len(self.history) > HISTORY_LENGTH:
            self.history.pop(0)

    def _handle_structure_collisions(self, bases):
        raw_size = self.dna.traits["size"]
        physics_size = max(12.0, min(24.0, raw_size * 0.6))
        collided_this_frame = False
        max_speed = self.dna.traits["speed"]

        for base in bases:
            for struct in base.outposts:
                dx = self.x - struct.x
                dy = self.y - struct.y
                dist_s = math.hypot(dx, dy)
                min_dist = physics_size + struct.radius
                if dist_s < min_dist:
                    collided_this_frame = True
                    if dist_s == 0:
                        dx, dy = 1.0, 0.0
                        dist_s = 1.0
                    overlap = min_dist - dist_s
                    safety_padding = max(0.2, physics_size * 0.05)
                    self.x += (dx / dist_s) * (overlap + safety_padding)
                    self.y += (dy / dist_s) * (overlap + safety_padding)

                    if self.collision_streak > 3:
                        tangent_x, tangent_y = -(dy / dist_s), (dx / dist_s)
                        self.vx = tangent_x * max_speed * 1.3
                        self.vy = tangent_y * max_speed * 1.3
                        self.escape_timer = 12
                    else:
                        dot_product = self.vx * (dx / dist_s) + self.vy * (dy / dist_s)
                        if dot_product < 0:
                            self.vx -= 1.6 * dot_product * (dx / dist_s)
                            self.vy -= 1.6 * dot_product * (dy / dist_s)

        if collided_this_frame:
            self.collision_streak += 1
        elif self.escape_timer == 0:
            self.collision_streak = 0

    def _enforce_bounds(self, width, height):
        raw_size = self.dna.traits["size"]
        physics_size = max(12.0, min(24.0, raw_size * 0.6))
        if self.x - physics_size < 0:
            self.x = physics_size
            self.vx *= -0.8
        elif self.x + physics_size > width:
            self.x = width - physics_size
            self.vx *= -0.8
        if self.y - physics_size < 0:
            self.y = physics_size
            self.vy *= -0.8
        elif self.y + physics_size > height:
            self.y = height - physics_size
            self.vy *= -0.8

class EcosystemManager:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.active_population = []
        self.bases = []
        self.flora = [VegetationPatch(random.randint(50, width-50), random.randint(50, height-50)) for _ in range(15)]
        self.cycle_timer = 0
        self.is_night = False

    def spawn_baseline(self, x, y):
        self.active_population.append(InstanceAnimal(x, y, AnimalDNA(tier=1)))

    def process_frame_updates(self, unused_a=None, unused_b=False):
        self.cycle_timer += 1
        if self.cycle_timer >= DAY_NIGHT_CYCLE:
            self.cycle_timer = 0
            self.is_night = not self.is_night

        if not self.is_night and random.random() < FLORA_SPAWN_CHANCE and len(self.flora) < MAX_FLORA:
            self.flora.append(VegetationPatch(random.randint(40, self.width - 40), random.randint(40, self.height - 40)))

        for animal in self.active_population:
            animal.update_ai_behavior(self.width, self.height, self.flora, self.active_population, self.bases)

        # Base Management
        for animal in self.active_population:
            if animal.dna.tier >= 2:
                has_base = any(b.tier == animal.dna.tier for b in self.bases)
                if not has_base:
                    neighbors = [p for p in self.active_population if p.dna.tier == animal.dna.tier and math.hypot(animal.x - p.x, animal.y - p.y) < 140]
                    if len(neighbors) >= 3:
                        self.bases.append(HomeBase(animal.x, animal.y, animal.dna.tier, animal.dna.traits["color_profile"]))

        # Feeding Loop
        for animal in list(self.active_population):
            if animal.dna.diet_type == "herbivore":
                for plant in self.flora[:]:
                    if math.hypot(animal.x - plant.x, animal.y - plant.y) < (animal.dna.traits["size"] + plant.radius):
                        animal.energy = min(120.0, animal.energy + plant.nutrition)
                        for b in self.bases:
                            if b.tier == animal.dna.tier and math.hypot(animal.x - b.x, animal.y - b.y) < 300:
                                b.resource_reserve += animal.dna.traits.get("construction_iq", 0.2) * 30.0
                                if b.resource_reserve >= 40.0 and len(b.outposts) < MAX_OUTPOSTS:
                                    b.build_next_module()
                                    b.resource_reserve = 0.0
                        self.flora.remove(plant)
            else:
                for prey in list(self.active_population):
                    if prey is animal or prey.dna.tier >= animal.dna.tier:
                        continue
                    if math.hypot(animal.x - prey.x, animal.y - prey.y) < (animal.dna.traits["size"] + prey.dna.traits["size"]):
                        animal.energy = min(160.0, animal.energy + (prey.dna.tier * 22))
                        if prey in self.active_population:
                            self.active_population.remove(prey)

        # Evolutionary Merges
        active_snapshot = list(self.active_population)
        to_remove = set()
        to_add = []

        for i, a in enumerate(active_snapshot):
            if i in to_remove:
                continue
            for j in range(i + 1, len(active_snapshot)):
                if j in to_remove:
                    continue
                b = active_snapshot[j]

                if math.hypot(a.x - b.x, a.y - b.y) < (a.dna.traits["size"] + b.dna.traits["size"]):
                    idx_a = FIB_SEQ.index(a.dna.tier) if a.dna.tier in FIB_SEQ else -1
                    idx_b = FIB_SEQ.index(b.dna.tier) if b.dna.tier in FIB_SEQ else -1
                    can_merge = False
                    if idx_a != -1 and idx_b != -1 and abs(idx_a - idx_b) == 1:
                        can_merge = True
                    elif a.dna.tier == b.dna.tier:
                        can_merge = True
                    elif a.dna.tier == 1 and b.dna.tier == 1:
                        can_merge = True

                    if can_merge:
                        child_dna = execute_ai_merge(a.dna, b.dna)
                        to_add.append(InstanceAnimal((a.x + b.x) / 2, (a.y + b.y) / 2, child_dna))
                        to_remove.add(i)
                        to_remove.add(j)
                        break

        self.active_population = [anim for idx, anim in enumerate(active_snapshot) if idx not in to_remove and anim.energy > 0] + to_add