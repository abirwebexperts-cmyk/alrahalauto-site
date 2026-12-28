"""Owner observations mapped to service pages, never a diagnosis or price."""

MAIN_GUIDE = {
    "": [
        ("diagnostics", "Dashboard warning"),
        ("air-suspension-repair", "Car sits low overnight"),
        ("electrical-repair", "Battery keeps going flat"),
        ("periodic-service", "Service due"),
    ],
    "range-rover-vogue": [
        ("air-suspension-repair", "One corner drops overnight"),
        ("cooling-system-repair", "Coolant level keeps falling"),
        ("electrical-repair", "Battery drains while parked"),
        ("periodic-service", "Service due"),
    ],
    "range-rover-sport": [
        ("brake-service", "Vibration when braking"),
        ("air-suspension-repair", "Front end drops overnight"),
        ("range-rover-gearbox-repair", "Jerky gear changes"),
        ("transfer-case-differential", "Noise from the rear axle"),
    ],
    "range-rover-velar": [
        ("infotainment-repair", "Touchscreen freezes"),
        ("electrical-repair", "Door handles stick"),
        ("cooling-system-repair", "Coolant warning"),
        ("diagnostics", "Battery system warning"),
    ],
    "range-rover-evoque": [
        ("transfer-case-differential", "All-wheel drive warning"),
        ("range-rover-gearbox-repair", "Delayed gear changes"),
        ("turbo-repair", "Loss of power under load"),
        ("electrical-repair", "Tailgate stops responding"),
    ],
    "land-rover-defender": [
        ("air-suspension-repair", "Ride height warning"),
        ("infotainment-repair", "Pivi Pro screen issue"),
        ("cooling-system-repair", "Coolant loss"),
        ("diagnostics", "Uneven idle on a TD5"),
    ],
    "land-rover-discovery": [
        ("air-suspension-repair", "Slow to rise on startup"),
        ("brake-service", "Parking brake warning"),
        ("range-rover-engine-repair", "Engine noise on startup"),
        ("periodic-service", "Service due"),
    ],
}

# The key is the same make label as in the existing Branch 1 booking menu.
# The other two options on every make are warning lights and air conditioning.
BRANCH_GUIDE = {
    "": ("Rough gear changes", "Suspension noise"),
    "Mercedes-Benz": ("AIRMATIC drops overnight", "Harsh gear changes"),
    "BMW": ("Oil around the filter housing", "xDrive vibration"),
    "MINI": ("Oil leak", "Engine running unevenly"),
    "Audi": ("S tronic judder", "Frequent oil top-ups"),
    "Volkswagen": ("DSG shift hesitation", "Coolant loss"),
    "Porsche": ("PDK shift concern", "Coolant level falling"),
    "Chevrolet": ("V8 ticking noise", "Gearbox shudder"),
    "GMC": ("Vibration during shifts", "Uneven ride height"),
    "Cadillac": ("Suspension warning", "V8 ticking noise"),
    "Ford": ("Harsh gear changes", "Rattle on cold starts"),
    "Jeep": ("Ride height concern", "4WD system warning"),
    "Dodge": ("Engine ticking noise", "Rough gear changes"),
    "Ram": ("V8 ticking noise", "Gearbox hesitation"),
    "Bentley": ("Air suspension concern", "Electrical fault"),
    "Rolls-Royce": ("Uneven ride height", "Brake wear message"),
    "Jaguar": ("InControl screen issue", "Suspension noise"),
    "Maserati": ("Service due", "Electrical fault"),
}

# /brands/land-rover/ only: these two services are written for Range Rover, so their cards get Land Rover copy
# and link to the Defender and Discovery pages. Discovery Sport has no service pages, so it is named without a link.
LAND_ROVER_CARDS = {
    "range-rover-engine-repair": ("Land Rover Engine Repair", "TD5, TDV6, SDV6 and Ingenium engines", "engine repair"),
    "range-rover-gearbox-repair": ("Land Rover Gearbox Repair", "ZF automatic faults, fluid service, rebuilds", "gearbox repair"),
}
