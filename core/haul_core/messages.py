"""User-facing copy produced by the engine: plan notes, dispatch reasons, fuel reasons and verdicts.

Templates use ``str.format`` fields so the numbers stay structured in the decision record and only
the sentence lives here.
"""

from __future__ import annotations

PLAN_TOTAL = "The plan moves {tph:,.0f} t/h using {required:.1f} of {effective:.1f} effective trucks."
PLAN_TRUCK_BOUND = "Truck availability limits production: one more truck would add {marginal:,.0f} t/h."
PLAN_TRUCK_BOUND_PLAIN = "Truck availability limits production."
PLAN_SPARE_TRUCKS = "{spare:.1f} effective trucks are spare at this rate, so trucks are not the limit."
PLAN_DIG_BOUND = "{subject} digs at its full rate of {limit:,.0f} t/h."
PLAN_DUMP_BOUND = "{subject} receives its full capacity of {limit:,.0f} t/h."
PLAN_CV_MIN = "Calorific value at {subject} sits on the lower limit of the band."
PLAN_CV_MAX = "Calorific value at {subject} sits on the upper limit of the band."
PLAN_ASH_MAX = "Ash at {subject} sits on the upper limit of the band."
PLAN_MIN_FEED = "{subject} is fed exactly its minimum rate."
PLAN_SHORTFALL = "{subject} runs {tph:,.0f} t/h below its minimum feed."
PLAN_BLEND = "Coal to {subject}: {cv:,.0f} kcal/kg GAR and {ash:.1f} percent ash."
PLAN_BLEND_OUTSIDE = "No coal can reach {subject} inside the quality band with the faces available."
PLAN_NO_EXCAVATOR = "No excavator is available, so the plan is empty."

ASSIGN_REASON = (
    "{target} is {behind:.1f} min behind its planned {rate:,.0f} t/h; the truck needs {travel:.1f} min "
    "to get there and {queue:.1f} min of predicted queue, the best net gap of {count} candidates."
)
ASSIGN_REASON_ON_PLAN = (
    "No face is far enough behind plan to be worth the trip, so the truck goes where it starts loading "
    "soonest: {target} is {ahead:.1f} min ahead of its planned {rate:,.0f} t/h, {travel:.1f} min away with "
    "{queue:.1f} min of predicted queue."
)
ASSIGN_RUNNER_UP = " Runner-up {target}: {gap}, {travel:.1f} min away."
GAP_BEHIND = "{minutes:.1f} min behind plan"
GAP_AHEAD = "{minutes:.1f} min ahead of plan"
ASSIGN_JOINT = " Matched jointly with {batch} trucks deciding at the same moment (Hungarian method)."
ASSIGN_NONE = "No excavator has planned flow, so the truck waits at {node}."
FIXED_HOME = "Fixed assignment: back to home excavator {target}."
FIXED_FALLBACK = "Home excavator {home} is down; sent to {target}, the nearest working {material} face."
FIXED_NONE = "Home excavator {home} is down and no other {material} face works, so the truck waits."
ROUTE_REASON = (
    "Loaded at {excavator}: the route to {target} is {behind:.1f} min behind its planned {rate:,.0f} t/h, "
    "the furthest behind of the planned routes, {travel:.1f} min loaded haul."
)
ROUTE_REASON_AHEAD = (
    "Loaded at {excavator}: every planned route is on or ahead of plan, so the truck takes the route to "
    "{target}, the least ahead ({ahead:.1f} min ahead of its planned {rate:,.0f} t/h), {travel:.1f} min loaded haul."
)
ROUTE_ONLY = "Loaded at {excavator}: {target} is the only planned destination, {travel:.1f} min loaded haul."
ROUTE_FALLBACK = "Loaded at {excavator}: no planned route left, so {target}, the nearest destination for {material}."
ROUTE_FIXED = "Fixed assignment: {target} is the home dump of this truck."

REFUEL_FLOOR = "Fuel {fuel:.0f} percent is at or below the {floor:.0f} percent floor, so the truck refuels now."
REFUEL_WINDOW = (
    "Fuel {fuel:.0f} percent is inside the refuel window and the predicted bay queue is {wait:.1f} min, "
    "within the {limit:.0f} min limit."
)
REFUEL_DEFER = "Fuel {fuel:.0f} percent is inside the refuel window, but the bay queue would be {wait:.1f} min."
REFUEL_SHIFT_CHANGE = "Shift-change refuel: fuel {fuel:.0f} percent is below {threshold:.0f} percent."

PAYLOAD_COMPLIANT = "Meets the 10/10/20 policy."
PAYLOAD_MEAN_HIGH = "Mean payload is above target."
PAYLOAD_OVER_110 = "More than 10 percent of loads are above 110 percent of target."
PAYLOAD_OVER_120 = "At least one load is above 120 percent of target."
