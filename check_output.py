from src.simulation import SimulationInput, run_simulation
res = run_simulation(SimulationInput(20,'kt',36.75,3.04,300), 'data/population.tif', value_mode='count')
print(f"Type: {type(res.casualties_by_ring)}")
print(f"Value: {res.casualties_by_ring}")
