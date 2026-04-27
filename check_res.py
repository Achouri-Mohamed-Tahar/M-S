from src.simulation import SimulationInput, run_simulation
res = run_simulation(SimulationInput(20,'kt',36.75,3.04,300), 'data/population.tif', value_mode='count')
for attr in dir(res):
    if not attr.startswith('__'):
        print(f"{attr}: {getattr(res, attr)}")
