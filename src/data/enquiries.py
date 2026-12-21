"""Branch 1 enquiry topics and related reading for the main workshop."""

# Single-make pages can preselect a booking. The combined page needs a choice.
BRAND_TOPICS = {
    "bmw": [
        ("diagnostics", "ISTA diagnostics", "Which warning appeared on the dashboard?"),
        ("oil", "Oil leaks", "Oil around the filter housing or valve cover"),
        ("cooling", "Coolant loss", "Water pump, thermostat or expansion tank concerns"),
        ("engine", "Engine running issues", "Rough idle, hesitation or a VANOS warning"),
        ("gearbox", "ZF gearbox service", "A service interval or a change in shift quality"),
        ("drivetrain", "xDrive concerns", "Vibration on turns or a drivetrain warning"),
    ],
    "mercedes-benz": [
        ("diagnostics", "XENTRY diagnostics", "Share the exact message from the instrument cluster"),
        ("suspension", "AIRMATIC suspension", "One corner sits low after parking"),
        ("gearbox", "7G-Tronic and 9G-Tronic", "Delayed engagement or a harsh shift"),
        ("chain", "Timing chain inspection", "A rattle when starting the engine cold"),
        ("brake", "Brake system checks", "Brake wear messages or an SBC warning"),
        ("oil", "Oil leaks", "Visible oil under the car or a falling oil level"),
    ],
    "audi": [
        ("diagnostics", "ODIS diagnostics", "Send a photo of the warning on your Audi"),
        ("gearbox", "S tronic gearbox", "Judder at low speed or a gearbox warning"),
        ("oil", "TFSI oil consumption", "How often are you topping up between services?"),
        ("chain", "Timing chain and tensioner", "A brief rattle at the first start of the day"),
        ("suspension", "Air suspension", "A Q7 or A8 that loses height overnight"),
        ("drivetrain", "quattro drivetrain", "Noise or vibration under load"),
    ],
    "porsche": [
        ("diagnostics", "PIWIS diagnostics", "Tell us the model and exact warning message"),
        ("gearbox", "PDK servicing", "Service history or a change in shift behaviour"),
        ("cooling", "Cooling system", "Coolant loss or signs of a leaking pipe"),
        ("inspection", "Cylinder inspection", "Questions about oil use or bore scoring"),
        ("suspension", "Air suspension", "Ride height changes on a Cayenne or Panamera"),
        ("oil", "Scheduled maintenance", "Send the model year and current mileage"),
    ],
    "jaguar": [
        ("diagnostics", "Warning lights", "Which message appeared on your Jaguar?"),
        ("engine", "Ingenium engines", "Noise on startup or a change in performance"),
        ("turbo", "Supercharged V8", "Unusual noise or hesitation on acceleration"),
        ("screen", "InControl issues", "A blank screen or intermittent connectivity"),
        ("suspension", "Suspension checks", "A knock over bumps or uneven ride height"),
        ("oil", "Scheduled servicing", "Share the model, engine and last service mileage"),
    ],
    "bentley-rolls-royce": [
        ("oil", "Bentley servicing", "Continental GT or Bentayga maintenance enquiries"),
        ("wrench", "Rolls-Royce servicing", "Ghost or Cullinan maintenance enquiries"),
        ("suspension", "Air suspension", "Uneven ride height after parking"),
        ("electrical", "Electrical diagnosis", "Battery concerns or intermittent warning lights"),
        ("paint", "Bodywork", "Share a photo of the panel you want inspected"),
        ("shine", "Detailing", "Tell us which finish or surface needs attention"),
    ],
}

# Ordered by the next service a reader is likely to need.
ARTICLE_SERVICES = {
    "best-range-rover-garage-sharjah": ("diagnostics", "periodic-service", "pre-purchase-inspection"),
    "range-rover-air-suspension-problems-uae": ("air-suspension-repair", "diagnostics", "wheel-alignment-tyres"),
    "tdv6-timing-chain-warning-signs": ("timing-chain-replacement", "range-rover-engine-repair", "diagnostics"),
    "range-rover-service-cost-sharjah": ("periodic-service", "brake-service", "range-rover-gearbox-repair"),
    "range-rover-gearbox-fluid-lifetime-myth": ("range-rover-gearbox-repair", "periodic-service", "diagnostics"),
    "buying-used-range-rover-checklist": ("pre-purchase-inspection", "diagnostics", "oil-leak-repair"),
    "5-0-v8-supercharged-known-issues": ("cooling-system-repair", "timing-chain-replacement", "range-rover-engine-repair"),
    "evoque-haldex-service-guide": ("transfer-case-differential", "diagnostics", "periodic-service"),
    "summer-preparation-range-rover": ("ac-repair", "cooling-system-repair", "battery-replacement"),
    "range-rover-battery-drain-causes": ("electrical-repair", "battery-replacement", "diagnostics"),
    "ingenium-engine-oil-dilution-explained": ("periodic-service", "exhaust-dpf-repair", "range-rover-engine-repair"),
    "brake-judder-range-rover-sport": ("brake-service", "wheel-alignment-tyres", "steering-repair"),
    "terrain-response-explained": ("diagnostics", "transfer-case-differential", "air-suspension-repair"),
}
