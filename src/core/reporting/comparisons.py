"""
Contextual comparison functions.

Converts impact metrics to relatable real-world equivalents.
"""


def cost_to_coffee_cups(cost_usd: float) -> float:
    """
    Convert cost to cups of coffee.

    Args:
        cost_usd: Cost in USD

    Returns:
        Number of cups of coffee (assuming $5 per cup)
    """
    return cost_usd / 5.0


def energy_to_laptop_hours(energy_kwh: float) -> float:
    """
    Convert energy to laptop runtime hours.

    Args:
        energy_kwh: Energy in kWh

    Returns:
        Hours of laptop runtime (assuming 30W laptop = 0.03kW)
    """
    laptop_power_kw = 0.03  # 30W laptop
    return energy_kwh / laptop_power_kw


def energy_to_smartphone_charges(energy_kwh: float) -> float:
    """
    Convert energy to smartphone charge cycles.

    Args:
        energy_kwh: Energy in kWh

    Returns:
        Number of full smartphone charges (assuming 15Wh battery = 0.015kWh)
    """
    smartphone_battery_kwh = 0.015  # 15Wh battery
    return energy_kwh / smartphone_battery_kwh


def carbon_to_driving_miles(carbon_kg_co2e: float) -> float:
    """
    Convert carbon emissions to driving distance.

    Args:
        carbon_kg_co2e: Carbon in kg CO2e

    Returns:
        Miles driven in average car (assuming 0.4 kg CO2e per mile)
    """
    car_emissions_per_mile = 0.4  # kg CO2e per mile
    return carbon_kg_co2e / car_emissions_per_mile


def carbon_to_tree_years(carbon_kg_co2e: float) -> float:
    """
    Convert carbon emissions to tree absorption years.

    Args:
        carbon_kg_co2e: Carbon in kg CO2e

    Returns:
        Tree-years needed to absorb (assuming 20 kg CO2 per tree per year)
    """
    tree_absorption_per_year = 20.0  # kg CO2 per year
    return carbon_kg_co2e / tree_absorption_per_year


def water_to_toilet_flushes(water_liters: float) -> float:
    """
    Convert water consumption to toilet flushes.

    Args:
        water_liters: Water in liters

    Returns:
        Number of toilet flushes (assuming 6 liters per flush)
    """
    flush_volume_liters = 6.0
    return water_liters / flush_volume_liters


def water_to_shower_minutes(water_liters: float) -> float:
    """
    Convert water consumption to shower duration.

    Args:
        water_liters: Water in liters

    Returns:
        Minutes of shower time (assuming 9 liters per minute)
    """
    shower_flow_rate = 9.0  # liters per minute
    return water_liters / shower_flow_rate


def tokens_to_text_pages(tokens: int) -> float:
    """
    Convert token count to text pages.

    Args:
        tokens: Number of tokens

    Returns:
        Approximate number of text pages (assuming ~1000 tokens per page)
    """
    tokens_per_page = 1000  # ~750 words * 1.3 tokens/word
    return tokens / tokens_per_page
