import math
import random
import tempfile
import unittest
from pathlib import Path

from genesis.config import Config
from genesis.controller import steer
from genesis.geometry import Vector2, toroidal_distance, wrap_position
from genesis.models import Food, Organism, Traits
from genesis.perception import Observation, sense
from genesis.simulation import Simulation
from genesis.world import World


class GenesisTests(unittest.TestCase):
    def test_category_defaults_learning_and_probability(self):
        config = Config()
        simulation = Simulation(config)
        self.assertEqual(simulation.organisms[0].learned_values, {"NORMAL": 0.0, "POISON": 0.0, "PREMIUM": 0.0})
        self.assertEqual(config.category_energy, {"NORMAL": 10.0, "POISON": -20.0, "PREMIUM": 40.0})
        expected = {0: 1.0, -6: 0.8320183851, -10: 0.5, -20: 0.01798620996}
        for value, probability in expected.items():
            self.assertAlmostEqual(Simulation.consume_probability(value), probability, places=7)
        learned = 0.0
        results = []
        for _ in range(3):
            learned += config.alpha * (-20.0 - learned)
            results.append(learned)
        self.assertEqual(results, [-6.0, -10.2, -13.139999999999999])

    def test_category_food_sampling_and_config_validation(self):
        config = Config(food_count=30, random_seed=19)
        world = World(config, random.Random(19))
        self.assertEqual(len(world.foods), 30)
        self.assertTrue(all(food.category in config.CATEGORIES and food.energy == config.category_energy[food.category] for food in world.foods))
        with self.assertRaises(ValueError):
            Config(category_probabilities={"NORMAL": 0.5, "POISON": 0.3, "PREMIUM": 0.3})

    def test_toroidal_wrapping(self):
        self.assertEqual(wrap_position(Vector2(101, -2), 100, 100), Vector2(1, 98))
        self.assertAlmostEqual(toroidal_distance(Vector2(99, 50), Vector2(1, 50), 100, 100), 2)

    def test_controller(self):
        config = Config()
        self.assertAlmostEqual(steer(Observation(1, 0), config), math.pi / 4)
        self.assertAlmostEqual(steer(Observation(0, 1), config), -math.pi / 4)
        self.assertAlmostEqual(steer(Observation(0, 0), config), 0.0)
        self.assertAlmostEqual(steer(Observation(10, 0), config), math.pi / 4)

    def test_sensor_left_vs_right(self):
        config = Config()
        world = World(config, random.Random(1))
        world.foods = [Food(0, Vector2(50, 52), 60.0)]
        organism = Organism(
            0, Vector2(50, 50), 0.0, 100.0,
            Traits(1.0, 0.5, 10.0)
        )
        observation = sense(organism, world, config)
        self.assertGreater(observation.left_signal, observation.right_signal)

    def test_food_consumption_and_replacement(self):
        config = Config(population_size=1, food_count=1, max_ticks=1, random_seed=1)
        simulation = Simulation(config)
        organism = simulation.organisms[0]
        food = simulation.world.foods[0]
        organism.heading = 0.0
        organism.position = Vector2(50.0, 50.0)
        food.position = Vector2(50.0 + organism.traits.movement_speed, 50.0)
        simulation.step()
        self.assertEqual(len(simulation.world.foods), 1)
        self.assertGreater(organism.energy, 100.0)
        self.assertEqual(organism.food_consumed_count, 1)

    def test_death(self):
        config = Config(population_size=1, food_count=0, max_ticks=1, random_seed=1)
        simulation = Simulation(config)
        organism = simulation.organisms[0]
        organism.energy = 0.6
        simulation.step()
        self.assertFalse(organism.alive)
        self.assertEqual(organism.death_tick, 1)

    def test_exact_zero_can_consume_food(self):
        config = Config(population_size=1, food_count=1, max_ticks=1, random_seed=1)
        simulation = Simulation(config)
        organism = simulation.organisms[0]
        food = simulation.world.foods[0]
        organism.heading = 0.0
        organism.position = Vector2(50.0, 50.0)
        organism.energy = config.base_metabolic_cost + organism.traits.movement_energy_cost
        food.position = Vector2(50.0 + organism.traits.movement_speed, 50.0)
        simulation.step()
        self.assertTrue(organism.alive)
        self.assertAlmostEqual(organism.energy, config.category_energy[food.category])

    def test_reproducibility(self):
        config = Config(random_seed=123, max_ticks=50)
        a = Simulation(config)
        b = Simulation(config)
        a.run()
        b.run()
        self.assertEqual(a.telemetry.rows, b.telemetry.rows)
        self.assertEqual(
            [(o.energy, o.death_tick) for o in a.organisms],
            [(o.energy, o.death_tick) for o in b.organisms],
        )
        self.assertEqual(a.world.foods, b.world.foods)
        self.assertEqual(a.telemetry.encounter_events, b.telemetry.encounter_events)
        self.assertEqual(a.telemetry.metrics, b.telemetry.metrics)

    def test_population_size_and_trait_ranges(self):
        config = Config(random_seed=7)
        simulation = Simulation(config)
        self.assertEqual(len(simulation.organisms), 100)
        for organism in simulation.organisms:
            self.assertGreaterEqual(organism.traits.movement_speed, config.min_speed)
            self.assertLessEqual(organism.traits.movement_speed, config.max_speed)
            self.assertGreaterEqual(organism.traits.movement_energy_cost, config.min_movement_cost)
            self.assertLessEqual(organism.traits.movement_energy_cost, config.max_movement_cost)
            self.assertGreaterEqual(organism.traits.sensory_range, config.min_sensory_range)
            self.assertLessEqual(organism.traits.sensory_range, config.max_sensory_range)


if __name__ == "__main__":
    unittest.main()
