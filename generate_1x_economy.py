#!/usr/bin/env python3
"""
generate_1x_economy.py

Generates 1x (normal vanilla-scale) economy files for Ships and Ship Upgrades
from the master 10x overhaul files.

Vanilla upgrades and ship prices are restored to their exact vanilla values.
New custom upgrades (AFC, FCS, CCS, etc.) are scaled down by 10x.
"""

import os
import sys
import shutil
import re
import argparse

VANILLA_PRICES = {
    # Scarab
    'ScarabHullBase': 1980,
    'ScarabLightBase': 500,
    'ScarabLightAdditional': 1600,
    'ScarabLightAdditionalLanding': 2300,
    'ScarabLocatorBase': 500,
    'ScarabLocatorWaterProof': 28500,
    'ScarabLocatorCargoRange': 7300,
    'ScarabLocatorCargoRange2': 19300,
    'ScarabWingsBase': 550,
    'ScarabWingsLight': 12600,
    'ScarabWingsPlane': 9550,
    'ScarabWingsShuttle': 6200,
    'ScarabWingsTransform': 52200,
    'ScarabEnginesBase': 1500,
    'ScarabEnginesWaterProof': 12500,
    'ScarabEnginesPower1': 5499,
    'ScarabEnginesPower2': 52499,
    'ScarabEnginesEconomy': 18200,
    'ScarabFuelTankAdditional': 4599,
    'ScarabFuelTankAdditional1': 16500,
    'ScarabFuelTankAdditional2': 28500,
    'ScarabFuelTankAdditional3': 32400,
    'ScarabFuelTankConsumption': 13500,
    'ScarabChassisBase': 500,
    'ScarabChassisAdvance': 2999,
    'ScarabChassisWaterProof': 34999,
    'ScarabChassisLight': 11090,
    'Scarab_VIP_Cabine': 4599,
    'ScarabCargoWeight': 3500,
    'ScarabCargoWeight1': 7899,
    'ScarabCargoCount': 4899,

    # Ox
    'OxHullBase': 17000,
    'OxWingsBase': 4500,
    'OxWingsStandart': 4000,
    'OxWingsDrag': 11799,
    'OxWingsPower': 12300,
    'OxWingsPower2': 25199,
    'OxWingsPower3': 8000,
    'OxWingsPower4': 8000,
    'OxFuelTankExt': 8399,
    'OxFuelTankExt2': 28599,
    'OxFuelTankProtector': 32399,
    'OxFuelTankIntExtendor': 52399,
    'OxEngineBase': 3900,
    'OxEnginePower1': 9890,
    'OxEngineConsumOld': 10000,
    'OxEnginePower2': 25699,
    'OxEnginePower3Old': 35000,
    'OxEngineConsum': 12899,
    'OxEnginePower5': 170000,
    'OxEnginePower3': 100000,
    'OxEnginePower7': 200000,
    'OxLocatorBase': 500,
    'OxCargoWeight1': 4899,
    'OxCargoWeight2': 26299,
    'OxCargoSafe1': 15799,
    'OxCargoSafe2': 35999,
    'OxCargoScan': 12000,
    'OxCargoLightWeight': 12000,
    'OxPassangerCargo': 12000,
    'OxCustomUpgradeConsume': 12499,
    'OxChassisBase': 4000,
    'OxChassisHard': 6129,
    'OxChassisLight': 16299,
    'OxChassisWaterproof': 999,
    'OxChassisDrive': 6199,

    # Ballena
    'BallenaHullBase': 10000,
    'Ballena_ChassisGroup': 8500,
    'Ballena_ChassisGroupHard': 50000,
    'Ballena_ChassisGroupLight': 65700,
    'BallenaWingsStandart': 25000,
    'BallenaWingsPower1': 75000,
    'BallenaWingsLight': 50000,
    'BallenaFuelTankExt': 75000,
    'BallenaFuelTankExt2': 150000,
    'BallenaFuelTankProtector': 50000,
    'BallenaEngineBase': 25000,
    'BallenaEngineLight': 75000,
    'BallenaEnginePower1': 150000,
    'BallenaLocatorBase': 500,
    'BallenaCargoWeight': 57000,

    # Universal
    'UniversalAREconomizer': 32700,
    'UniversalAREconomizerLight': 3600,
    'UniversalTuner_EcoPower': 499,
    'UniversalTuner_Eco': 499
}

VANILLA_SHIP_PRICES = {
    'ScarabShip.json': 1000,
    'OxShip.json': 3700,
    'BallenaShip.json': 20000
}

def scale_upgrades_file(filepath):
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    count = 0

    def repl(m):
        nonlocal count
        count += 1
        prefix = m.group(1)
        name = m.group(2)
        middle = m.group(3)
        old_price = int(m.group(4))

        if name in VANILLA_PRICES:
            new_price = VANILLA_PRICES[name]
        else:
            if old_price <= 1:
                new_price = old_price
            else:
                new_price = int(round(old_price / 10.0))
                if new_price >= 100:
                    new_price = (new_price // 10) * 10

        return f'{prefix}"Name": "{name}"{middle}{new_price}'

    pattern = re.compile(
        r'(\{\s*)"Name"\s*:\s*"([^"]+)"((?:(?!\bName\b).)*?"PriceCredits"\s*:\s*)(\d+)',
        re.DOTALL
    )
    new_content = pattern.sub(repl, content)

    with open(filepath, 'w', encoding='utf-8-sig') as f:
        f.write(new_content)

    print(f"  Updated {count} upgrade prices in {os.path.basename(filepath)}")

def scale_ship_file(filepath, vanilla_price):
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    new_content, count = re.subn(r'("Price"\s*:\s*)\d+', rf'\g<1>{vanilla_price}', content, count=1)
    if count == 0:
        print(f"  Warning: 'Price' field not found in {os.path.basename(filepath)}")
    else:
        with open(filepath, 'w', encoding='utf-8-sig') as f:
            f.write(new_content)
        print(f"  Reset ship price to {vanilla_price} in {os.path.basename(filepath)}")

def main():
    parser = argparse.ArgumentParser(description="Generate 1x economy files for Ships and Ship Upgrades.")
    parser.add_argument("--input", default="Ships", help="Path to input Ships directory (10x master)")
    parser.add_argument("--output", required=True, help="Path to output Ships directory (where 1x files will be written)")
    args = parser.parse_args()

    input_dir = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output)

    if not os.path.exists(input_dir):
        print(f"Error: input directory not found: {input_dir}")
        sys.exit(1)

    print(f"Generating 1x economy files:")
    print(f"  Input (10x master): {input_dir}")
    print(f"  Output (1x target): {output_dir}")

    # Copy tree if input != output
    if input_dir != output_dir:
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
        shutil.copytree(input_dir, output_dir)

    # Process Upgrades
    upgrades_dir = os.path.join(output_dir, "Upgrades")
    if os.path.exists(upgrades_dir):
        for fname in os.listdir(upgrades_dir):
            if fname.endswith(".json"):
                scale_upgrades_file(os.path.join(upgrades_dir, fname))

    # Process Ships
    for fname, price in VANILLA_SHIP_PRICES.items():
        ship_path = os.path.join(output_dir, fname)
        if os.path.exists(ship_path):
            scale_ship_file(ship_path, price)

    print("1x economy generation complete!")

if __name__ == "__main__":
    main()
