import random
import numpy as np
from database import db

class GeneticAlgorithm:
    def __init__(self, population_size=100, generations=500, mutation_rate=0.1):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        
    def initialize_population(self, batches, subjects, faculty, rooms, days, time_slots):
        population = []
        for _ in range(self.population_size):
            timetable = {}
            for batch in batches:
                for subject in subjects:
                    if subject['department'] == batch['department'] and subject['semester'] == batch['semester']:
                        day = random.choice(days)
                        time_slot = random.choice(time_slots)
                        faculty_member = random.choice([f for f in faculty if f['department'] == subject['department']])
                        room = random.choice([r for r in rooms if r['capacity'] >= batch['student_count']])
                        
                        key = f"{batch['id']}_{subject['id']}"
                        timetable[key] = {
                            'batch_id': batch['id'],
                            'subject_id': subject['id'],
                            'faculty_id': faculty_member['id'],
                            'room_id': room['id'],
                            'day': day,
                            'time_slot': time_slot
                        }
            population.append(timetable)
        return population
    
    def fitness_function(self, timetable):
        conflicts = 0
        faculty_schedule = {}
        room_schedule = {}
        batch_schedule = {}
        
        for slot in timetable.values():
            # Faculty conflict
            faculty_key = (slot['faculty_id'], slot['day'], slot['time_slot'])
            if faculty_key in faculty_schedule:
                conflicts += 1
            else:
                faculty_schedule[faculty_key] = True
            
            # Room conflict
            room_key = (slot['room_id'], slot['day'], slot['time_slot'])
            if room_key in room_schedule:
                conflicts += 1
            else:
                room_schedule[room_key] = True
            
            # Batch conflict
            batch_key = (slot['batch_id'], slot['day'], slot['time_slot'])
            if batch_key in batch_schedule:
                conflicts += 1
            else:
                batch_schedule[batch_key] = True
        
        return 1.0 / (1.0 + conflicts)
    
    def crossover(self, parent1, parent2):
        child = {}
        for key in parent1:
            if random.random() > 0.5:
                child[key] = parent1[key]
            else:
                child[key] = parent2[key]
        return child
    
    def mutate(self, timetable, days, time_slots, faculty, rooms):
        for key in timetable:
            if random.random() < self.mutation_rate:
                timetable[key]['day'] = random.choice(days)
                timetable[key]['time_slot'] = random.choice(time_slots)
                timetable[key]['faculty_id'] = random.choice(faculty)['id']
                timetable[key]['room_id'] = random.choice(rooms)['id']
        return timetable
    
    def evolve(self, batches, subjects, faculty, rooms):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        time_slots = ['09:00-10:00', '10:00-11:00', '11:00-12:00', '12:00-13:00', 
                     '14:00-15:00', '15:00-16:00', '16:00-17:00']
        
        population = self.initialize_population(batches, subjects, faculty, rooms, days, time_slots)
        
        for generation in range(self.generations):
            # Evaluate fitness
            fitness_scores = [self.fitness_function(timetable) for timetable in population]
            
            # Select parents
            parents = []
            for _ in range(self.population_size // 2):
                parent1 = random.choices(population, weights=fitness_scores)[0]
                parent2 = random.choices(population, weights=fitness_scores)[0]
                parents.append((parent1, parent2))
            
            # Create new generation
            new_population = []
            for parent1, parent2 in parents:
                child1 = self.crossover(parent1, parent2)
                child2 = self.crossover(parent1, parent2)
                child1 = self.mutate(child1, days, time_slots, faculty, rooms)
                child2 = self.mutate(child2, days, time_slots, faculty, rooms)
                new_population.extend([child1, child2])
            
            population = new_population
        
        # Return best timetable
        best_timetable = max(population, key=self.fitness_function)
        return best_timetable