"""Second-life application matcher."""
from __future__ import annotations


def match_second_life(grade: str) -> dict:
    routes = {
        "A": {
            "application": "stationary_storage",
            "value_usd": 1200,
            "recommendation": "Deploy in home ESS or mild second-life EV duty cycle.",
        },
        "B": {
            "application": "backup_power",
            "value_usd": 750,
            "recommendation": "Use for backup power or low-duty industrial buffer.",
        },
        "C": {
            "application": "limited_second_life",
            "value_usd": 350,
            "recommendation": "Limited second-life; refurbish modules before redeployment.",
        },
        "R": {
            "application": "recycle",
            "value_usd": 0,
            "recommendation": "Route to disassembly and material recovery.",
        },
    }
    return routes.get(grade, routes["R"])
