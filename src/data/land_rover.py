"""Land Rover copy for the engine and gearbox services, whose shared text is written for Range Rover.

LAND_ROVER_CARDS: the two cards on /brands/land-rover/.
LAND_ROVER_PAGES: overrides for /services/<service>/<model>/. Any key left out falls back to data/services.py.
"note" is the paragraph under "<service> on the <model>".
"""

# Discovery Sport has no service pages, so the cards name it without a link.
LAND_ROVER_CARDS = {
    "range-rover-engine-repair": ("Land Rover Engine Repair", "TD5, TDV6, SDV6 and Ingenium engines", "engine repair"),
    "range-rover-gearbox-repair": ("Land Rover Gearbox Repair", "ZF automatic faults, fluid service, rebuilds", "gearbox repair"),
}

_WARRANTY = ("Do you offer a warranty on engine work?", "Yes. All engine repairs carry a parts and labour warranty, with the exact term confirmed in writing on your invoice before work starts.")
_FLUID = "Yes. Although marketed as lifetime fluid, ZF itself recommends a change around every 80,000 to 100,000 km. In Gulf heat and stop-start traffic we recommend closer to 60,000 km to protect the clutch packs."
_MECHATRONIC = ("Can a mechatronic unit be repaired rather than replaced?", "Often it can. Many faults are individual solenoids or the internal wiring loom, which we replace and then test. When a full unit is needed we fit a genuine or remanufactured part and code it to the vehicle.")
_COST = ("What is the cost of a gearbox rebuild?", "It depends on which components are worn. Send us your registration and symptoms on WhatsApp and we will give you an honest range before you visit.")

LAND_ROVER_PAGES = {
    ("range-rover-engine-repair", "land-rover-defender"): dict(
        short="Engine diagnosis, repair and rebuilds for every Defender, from the classic TD5 and Puma to the Ingenium and V8 L663.",
        intro=[
            "A Defender often works harder than other cars. Towing, idling in the heat and driving in dust all add wear, and small engine faults are easy to ignore until they become large ones. Tell us what you have noticed: a tick on cold start, a coolant level that keeps dropping, an uneven idle or a loss of power on a hill. We begin with compression, leak-down and live data tests before a single bolt is touched.",
            "The engine depends on the age of the car. The new L663 uses 2.0 and 3.0 Ingenium units or the 5.0 supercharged V8, while classic models run the TD5 or the later Puma diesel. Each has its own weak points, so we test for the faults that engine is known for and use genuine or OE-equivalent parts with factory torque procedures.",
        ],
        note="On a classic TD5, oil can travel along the injector harness to the engine control unit and cause a misfire or an uneven idle. On the new Defender, we look for coolant leaks around the auxiliary pumps, and for Ingenium oil dilution if the car mostly does short journeys.",
        includes=["Compression and cylinder leak-down testing", "Timing chain and tensioner replacement", "TD5 injector harness replacement and connector cleaning", "Head gasket, valve and cylinder head machining", "Crankshaft, bearing and piston ring rebuilds", "Turbocharger inspection and replacement", "Oil pump, cooler and sump reseal", "Post-repair road test and diagnostic report"],
        signs=["Ticking or rattling on cold start", "Uneven idle or misfire on a TD5", "Blue or white smoke from the exhaust", "Loss of power when towing or climbing", "Coolant level that keeps dropping", "Oil level rising between services"],
        faqs=[
            ("Is it worth rebuilding a Defender engine rather than replacing it?", "In most cases yes, especially on a classic where the original engine is part of the value. A rebuild renews only the worn components and usually costs considerably less than a new or reconditioned engine. We show you the measurements and let you decide."),
            ("Do you work on both classic and new Defenders?", "Yes. We look after classic TD5 and Puma models as well as the L663. Send us the year and engine on WhatsApp so we know what to prepare before you arrive."),
            ("How long does an engine rebuild take?", "A timing chain job is typically two to three days. A full rebuild with machining is usually seven to ten working days, depending on parts availability and the machining required."),
            _WARRANTY,
        ]),
    ("range-rover-engine-repair", "land-rover-discovery"): dict(
        short="Engine diagnosis, repair and rebuilds for Discovery 3, 4 and 5, including TDV6 and SDV6 timing belts and crankshaft faults.",
        intro=[
            "The Discovery is a heavy family car that often tows and covers long distances, so engine faults deserve early attention. A knock from low in the engine, a coolant level that keeps dropping or a loss of power under load should not wait. We begin with evidence, running compression, leak-down and live data tests before recommending any work.",
            "Discovery 3 and 4 diesels use the 2.7 TDV6 and the 3.0 TDV6 or SDV6. These engines have front and rear timing belts that must be replaced on schedule, and crankshaft bearing failure is their best-known serious fault. Newer Ingenium engines in the Discovery 5 use a timing chain instead. We repair and rebuild in-house with genuine or OE-equivalent parts and factory torque procedures.",
        ],
        note="Crankshaft bearing trouble on the 3.0 diesel usually starts as a deep knocking or rumbling sound. If you hear it, stop the engine and ask us about recovery, because driving on can destroy it. Timing belts age as well as wear, so tell us the year, the mileage and when the belts were last changed.",
        includes=["Compression and cylinder leak-down testing", "Front and rear timing belt replacement on TDV6 and SDV6", "Timing chain and tensioner replacement on Ingenium and V8", "Crankshaft, bearing and piston ring rebuilds", "Head gasket, valve and cylinder head machining", "Turbocharger inspection and replacement", "Oil pump, cooler and sump reseal", "Post-repair road test and diagnostic report"],
        signs=["Deep knocking or rumbling from the engine", "Timing belts due by age or mileage", "Loss of power and reduced turbo boost", "Blue or white smoke from the exhaust", "Coolant level that keeps dropping", "Oil or coolant contamination on the dipstick"],
        faqs=[
            ("Is it worth rebuilding a Discovery engine rather than replacing it?", "It depends on the damage. When the block is sound, a rebuild renews only the worn components and usually costs considerably less than a new or reconditioned engine. After a crankshaft failure the block can be damaged too, so we measure it first and show you the results."),
            ("Does the Discovery TDV6 have a timing belt or a chain?", "The 2.7 and 3.0 TDV6 and SDV6 have two belts, one at the front for the camshafts and one at the rear for the fuel pump. Both have a replacement interval, and it is shorter for hard use. The Ingenium engines use a timing chain."),
            ("How long does an engine rebuild take?", "A full rebuild with machining is usually seven to ten working days, depending on parts availability and the machining required. Timing work is quicker, and we confirm the time with your quote."),
            _WARRANTY,
        ]),
    ("range-rover-gearbox-repair", "land-rover-defender"): dict(
        short="Gearbox diagnosis, fluid service and repair for the Defender, from the L663 eight-speed automatic to classic TD5 and Puma drivelines.",
        intro=[
            "The new Defender uses a ZF eight-speed automatic. It is a strong gearbox, but it is not 'sealed for life' in the way many owners have been told. Fluid degrades, valve body solenoids wear, and faults show up as harsh downshifts, delayed engagement or a warning on the dashboard. We change the fluid at the correct temperature with the correct adaptation reset, and test the valve body before suggesting a rebuild.",
            "Classic Defenders are different. TD5 and Puma models use a manual gearbox with a separate transfer box. On the Puma, the splined shaft that joins the two can wear. It starts as a clunk when you take up drive and can end in a complete loss of drive, so have it checked early.",
        ],
        note="Towing, sand driving and low-range work put extra heat into the gearbox, transfer box and differentials. If your Defender does any of these often, it is worth changing the fluids earlier than the schedule suggests.",
        includes=["ZF 8HP fluid and filter service with adaptation reset", "Valve body and mechatronic unit repair", "Torque converter and clutch pack rebuild", "Gearbox to transfer box shaft inspection on Puma models", "Transfer case and differential oil services", "Drive shaft, propshaft and CV joint replacement", "Gearbox software update and calibration"],
        signs=["Harsh or delayed gear changes", "Gearbox fault message or restricted performance", "Clunk when pulling away or lifting off the throttle", "Shuddering at low speed", "Slipping under acceleration", "Oil leak from the gearbox or transfer box"],
        faqs=[
            ("Does the new Defender gearbox really need a fluid change?", _FLUID),
            ("Why does my Defender Puma clunk when I pull away?", "Wear in the shaft between the gearbox and the transfer box is a common cause on 2007 to 2016 models. Worn propshaft joints or play in a differential can sound similar, so we inspect the whole driveline before quoting."),
            _MECHATRONIC,
            _COST,
        ]),
    ("range-rover-gearbox-repair", "land-rover-discovery"): dict(
        short="ZF six and eight-speed automatic diagnosis, fluid service and rebuilds for Discovery 3, 4 and 5, plus transfer case work.",
        intro=[
            "Which gearbox your Discovery has depends on its age. Discovery 3 and earlier Discovery 4 models use a ZF six-speed automatic, while later Discovery 4 models and the Discovery 5 use the ZF eight-speed. Neither is 'sealed for life' in the way many owners have been told. Fluid degrades, valve body solenoids wear, and mechatronic units develop faults.",
            "On the six-speed, owners usually notice the revs flaring between gears or a harsh shift. On the eight-speed, look out for leaks, delayed engagement and a gearbox warning. We change the fluid at the correct temperature with the correct adaptation reset, test valve bodies on the bench, and rebuild with new clutch packs, seals and torque converter when the wear calls for it.",
        ],
        note="A Discovery often tows or carries seven people, and both put extra heat into the gearbox. If yours does this regularly, an early fluid change costs far less than a rebuild. We can check the transfer case and differentials at the same visit.",
        includes=["ZF 6HP and 8HP fluid and filter service with adaptation reset", "Valve body and mechatronic unit repair", "Torque converter and clutch pack rebuild", "Transfer case and differential oil services", "Drive shaft, propshaft and CV joint replacement", "Gearbox software update and calibration"],
        signs=["Revs flaring between gears", "Harsh or delayed gear changes", "Gearbox fault message or restricted performance", "Shuddering at low speed", "Slipping under acceleration or when towing", "Fluid leak beneath the transmission"],
        faqs=[
            ("Does the Discovery gearbox really need a fluid change?", _FLUID),
            ("Does my Discovery have a six-speed or an eight-speed gearbox?", "Discovery 3 and earlier Discovery 4 models have six speeds. The eight-speed arrived on the Discovery 4 from around 2012, depending on the engine, and the Discovery 5 has it too. Send us the year and engine and we will confirm it."),
            _MECHATRONIC,
            _COST,
        ]),
}
