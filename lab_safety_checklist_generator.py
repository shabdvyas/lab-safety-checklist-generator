"""Lab safety checklist generator.

Given an experiment's hazards (chemicals, heat, electricity, glass,
biology), generates a before/during/after checklist with required PPE
and a risk rating, ready to paste into a lab notebook.
"""
from dataclasses import dataclass

HAZARD_RULES = {
    "acid": {"ppe": ["safety goggles", "gloves"],
             "checks": ["Add acid to water, never water to acid",
                        "Keep neutraliser (sodium bicarbonate) nearby"],
             "risk": 3},
    "flammable": {"ppe": ["safety goggles"],
                  "checks": ["No open flames near solvent",
                             "Keep fire extinguisher location known"],
                  "risk": 3},
    "heat": {"ppe": ["heat-proof gloves"],
             "checks": ["Use tongs for hot apparatus",
                        "Let equipment cool before packing away"],
             "risk": 2},
    "electricity": {"ppe": ["insulated gloves"],
                    "checks": ["Check insulation on wires",
                               "Switch off before changing circuit"],
                    "risk": 2},
    "glass": {"ppe": ["safety goggles"],
              "checks": ["Inspect glassware for cracks",
                         "Use dustpan, never hands, for broken glass"],
              "risk": 1},
    "biology": {"ppe": ["gloves", "lab coat"],
                "checks": ["Disinfect bench before and after",
                           "Dispose cultures in biohazard bag"],
                "risk": 2},
    "toxic": {"ppe": ["safety goggles", "gloves", "lab coat"],
              "checks": ["Work in fume hood",
                         "Label waste container before starting"],
              "risk": 4},
}

UNIVERSAL = ["Tie back long hair and remove loose jewellery",
             "Know eyewash and first-aid locations",
             "Read the full procedure before touching equipment"]


@dataclass
class Checklist:
    experiment: str
    risk_rating: str
    ppe: list
    before: list
    during: list
    after: list


def generate(experiment, hazards):
    unknown = [h for h in hazards if h not in HAZARD_RULES]
    if unknown:
        raise ValueError(f"unknown hazards: {unknown}; "
                         f"choose from {sorted(HAZARD_RULES)}")
    ppe = []
    during = []
    risk = 0
    for hazard in hazards:
        rule = HAZARD_RULES[hazard]
        risk = max(risk, rule["risk"])
        for item in rule["ppe"]:
            if item not in ppe:
                ppe.append(item)
        during.extend(rule["checks"])
    rating = {0: "Minimal", 1: "Low", 2: "Medium", 3: "High",
              4: "Very high - teacher supervision required"}[risk]
    before = UNIVERSAL + [f"Put on PPE: {', '.join(ppe)}"] if ppe else UNIVERSAL
    after = ["Wash hands thoroughly",
             "Clean and return all apparatus",
             "Report any breakage, spill or injury to the teacher"]
    return Checklist(experiment, rating, ppe, before, during, after)


def format_checklist(checklist):
    lines = [f"Lab safety checklist: {checklist.experiment}",
             f"Risk rating: {checklist.risk_rating}",
             f"PPE: {', '.join(checklist.ppe) or 'none'}",
             "Before:"]
    lines += [f"  [ ] {item}" for item in checklist.before]
    lines.append("During:")
    lines += [f"  [ ] {item}" for item in checklist.during]
    lines.append("After:")
    lines += [f"  [ ] {item}" for item in checklist.after]
    return "\n".join(lines)


def combined_risk(experiments):
    """Worst risk rating across a week of planned experiments."""
    order = ["Minimal", "Low", "Medium", "High"]
    worst = "Minimal"
    for name, hazards in experiments.items():
        rating = generate(name, hazards).risk_rating
        base = rating.split(" -")[0]
        if order.index(base) > order.index(worst):
            worst = base
    return worst


if __name__ == "__main__":
    checklist = generate("Titration of HCl with NaOH",
                         ["acid", "glass", "toxic"])
    print(format_checklist(checklist))
    print("Week's worst risk:", combined_risk(
        {"Titration": ["acid", "glass"], "Circuit": ["electricity"]}))
