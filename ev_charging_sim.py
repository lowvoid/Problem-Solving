import random
import pandas as pd

# 1. Read Excel files
arrival = pd.read_excel("ev_interarrival.xlsx")
service = pd.read_excel("ev_charging_service.xlsx")

# 2. Calculate Cumulative Probability and Segments
arrival["Cumulative"] = arrival["Probability"].cumsum()
service["Cumulative"] = service["Probability"].cumsum()

arrival["Segments"] = (arrival["Cumulative"] * 1000).round().astype(int)
service["Segments"] = (service["Cumulative"] * 1000).round().astype(int)

print(arrival)
print(service)


# 3. Random sampling functions
def get_random_ia_time():
    digits = random.randint(0, 999)

    if digits == 0:
        digits = 1000

    for i in range(len(arrival)):
        previous = 0 if i == 0 else arrival["Segments"].iloc[i - 1]
        current = arrival["Segments"].iloc[i]

        if digits > previous and digits <= current:
            return int(arrival["Interarrival Time (min)"].iloc[i])

    return int(arrival["Interarrival Time (min)"].iloc[-1])


def get_random_service_time():
    digits = random.randint(0, 999)

    if digits == 0:
        digits = 1000

    for i in range(len(service)):
        previous = 0 if i == 0 else service["Segments"].iloc[i - 1]
        current = service["Segments"].iloc[i]

        if digits > previous and digits <= current:
            return int(service["Charging Time (min)"].iloc[i])

    return int(service["Charging Time (min)"].iloc[-1])


# 4. Simulation parameters
random.seed(42)

vehicle_count = 30

CHARGING_RATE_KW_PER_MIN = 1.5  # 1.5 kWh per minute (equivalent to a 90 kW fast charger)
PRICE_PER_KWH_EGP = 6.50


# 5. Simulation
rows = []

for i in range(vehicle_count):

    previous_row = rows[i - 1] if i > 0 else None

    ia = None if previous_row is None else get_random_ia_time()

    arrival_time = 0 if previous_row is None else ia + previous_row["Arrival Time"]

    charging_time = get_random_service_time()

    charging_begins = arrival_time

    if previous_row is not None and previous_row["Time Charging Ends"] > arrival_time:
        charging_begins = previous_row["Time Charging Ends"]

    charging_ends = charging_begins + charging_time

    waiting_time = charging_begins - arrival_time

    total_time = waiting_time + charging_time

    idle_time = 0 if previous_row is None else charging_begins - previous_row["Time Charging Ends"]

    energy_kwh = round(charging_time * CHARGING_RATE_KW_PER_MIN, 2)

    revenue_egp = round(energy_kwh * PRICE_PER_KWH_EGP, 2)

    my_vehicle = {
        "Vehicle": i + 1,
        "Interarrival Time": ia,
        "Arrival Time": arrival_time,
        "Charging Time": charging_time,
        "Time Charging Begins": charging_begins,
        "Time Charging Ends": charging_ends,
        "Waiting Time in Queue": waiting_time,
        "Time Vehicle in Station": total_time,
        "Idle Time of Charger": idle_time,
        "Energy Delivered (kWh)": energy_kwh,
        "Session Revenue (EGP)": revenue_egp
    }

    rows.append(my_vehicle)


table = pd.DataFrame(rows)

# 6. Print and save simulation results
print(table)

table.to_excel("ev_charging_result.xlsx", index=False)

# 7. Performance Measures
waiting_time = table["Waiting Time in Queue"]
waited_count = waiting_time[waiting_time > 0].count()
avg_wait_all = waiting_time.sum() / vehicle_count
prob_wait = waited_count / vehicle_count
avg_wait_who_wait = waiting_time.sum() / waited_count if waited_count > 0 else 0

print("\n=== Performance Measures ===")
print("Average Waiting Time:", round(avg_wait_all, 2), "min")
print("Probability of Waiting:", round(prob_wait, 2))
print("Average Waiting Time of Those Who Wait:", round(avg_wait_who_wait, 2), "min")

idle_time = table["Idle Time of Charger"]
total_sim_time = table["Time Charging Ends"].iloc[-1]
prop_idle_charger = idle_time.sum() / total_sim_time

print("Proportion of Idle Charger:", round(prop_idle_charger, 4))

charging_times = table["Charging Time"]
average_service_time = charging_times.sum() / vehicle_count
print("Average Service Time =", round(average_service_time, 2), "min")

times_in_system = table["Time Vehicle in Station"]
average_time_in_system = times_in_system.sum() / vehicle_count
print("Average Time a Customer Spends in the System =", round(average_time_in_system, 2), "min")

print("Charger Utilization Rate:", round((1 - prop_idle_charger) * 100, 2), "%")

total_energy = table["Energy Delivered (kWh)"].sum()
total_revenue = table["Session Revenue (EGP)"].sum()

print("Total Energy Delivered:", round(total_energy, 2), "kWh")
print("Total Station Revenue:", round(total_revenue, 2), "EGP")