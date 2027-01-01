"""Heating/cooling circuit 3 on the WPE-I, read-only (issue-31, owner decision 2027-01-01).

Values come from the owner's read-only 6.1.5 probe (probe-20270101-165059): HC3 runs as a
cooling circuit, its enable coil 16 is off and T81 reads 21.04 °C.
"""

from __future__ import annotations

import pytest

from genesis_wp import PRESENT, ThermiaGenesis
from genesis_wp.capabilities import evaluate
from genesis_wp.const import (
    ATTR_HOLDING_SEASONAL_COOLING_TEMPERATURE_OUTDOOR_MIXING_VALVE_2,
    ATTR_HOLDING_SEASONAL_HEATING_TEMPERATURE_OUTDOOR_MIXING_VALVE_2,
    KEY_ENUM,
    MODEL_CALIBRA_RXT,
    MODEL_STIEBEL_WPE_I_071,
    REGISTERS,
)

from .harness import PROFILE_615, emulator_client

pytestmark = pytest.mark.fixture


async def updated_client(emu) -> ThermiaGenesis:
    client = emulator_client(emu.host, port=emu.port, kind=emu.profile.model, delay=0)
    try:
        await client.async_update()
    finally:
        await client.close()
    return client


async def test_heating_circuit_3_values_decode_at_stiebel_scale(start_emulator):
    emu = await start_emulator(PROFILE_615)
    data = (await updated_client(emu)).data
    assert data["input_mix_valve_2_supply_line_temperature"] == 21.04
    assert data["input_desired_temperature_distribution_circuit_mix_valve_2"] == 0.0
    assert data["holding_min_limitation_set_point_curve_radiator_mix_valve_2"] == 10.0
    assert data["holding_desired_cooling_temperature_setpoint_mixing_valve_2"] == 18.0
    mode = data["holding_selected_mode_for_mixing_valve_2"]
    assert mode == 1
    assert REGISTERS["holding_selected_mode_for_mixing_valve_2"][KEY_ENUM][MODEL_STIEBEL_WPE_I_071][mode] == "cool"
    assert emu.writes == []
    assert {r.function_code for r in emu.requests} <= {1, 2, 3, 4}


async def test_supply_sensor_sentinel_reads_none(start_emulator):
    emu = await start_emulator(PROFILE_615, overrides={("input_registers", 99): 20000})
    client = await updated_client(emu)
    assert client.data["input_mix_valve_2_supply_line_temperature"] is None


async def test_capability_follows_enable_coil_16(start_emulator):
    off = (await updated_client(await start_emulator(PROFILE_615))).capabilities["heating_circuit_3"]
    assert (off.state, off.enabled) == (PRESENT, False)
    on = (await updated_client(await start_emulator(PROFILE_615, overrides={("coils", 16): 1}))).capabilities[
        "heating_circuit_3"
    ]
    assert (on.state, on.enabled) == (PRESENT, True)


def test_capability_absent_on_a_model_without_circuit_3_registers():
    assert "heating_circuit_3" not in evaluate(MODEL_CALIBRA_RXT, {})


def test_seasonal_temperatures_307_308_stay_disabled_on_the_wpe_i():
    # Their scale differs between Thermia (100) and Stiebel (1); enabling them is a separate issue.
    for name in (
        ATTR_HOLDING_SEASONAL_COOLING_TEMPERATURE_OUTDOOR_MIXING_VALVE_2,
        ATTR_HOLDING_SEASONAL_HEATING_TEMPERATURE_OUTDOOR_MIXING_VALVE_2,
    ):
        assert not REGISTERS[name][MODEL_STIEBEL_WPE_I_071], name
