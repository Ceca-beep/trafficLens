"""The 12 template categories, and the groups that cover several of them."""

from dataclasses import dataclass
from typing import Annotated

from pydantic import AfterValidator


@dataclass(frozen=True)
class Category:
    """One category column of Raport_zilnic.xlsx."""

    id: str
    column: str
    name_ro: str  # exactly as in the template, including the cedilla in "ş"
    name_en: str


@dataclass(frozen=True)
class Group:
    """Several template categories counted together."""

    id: str
    columns: tuple[str, ...]
    name_en: str


CATEGORIES = (
    Category("bicycle_motorcycle", "C", "Biciclete şi motociclete", "Bicycles and motorcycles"),
    Category("car", "D", "Autoturisme", "Passenger cars"),
    Category("minibus", "E", "Microbuze cu max. 8+1 locuri", "Minibuses, max. 8+1 seats (vans)"),
    Category(
        "light_truck",
        "F",
        "Autocamionete şi autospeciale cu MTMA ≤ 3,5t",
        "Light trucks and special vehicles ≤ 3.5 t",
    ),
    Category("truck_2_axles", "G", "Autocamioane şi derivate cu 2 axe", "Trucks with 2 axles"),
    Category(
        "truck_3_4_axles",
        "H",
        "Autocamioane şi derivate cu 3 sau 4 axe",
        "Trucks with 3 or 4 axles",
    ),
    Category(
        "articulated_truck",
        "I",
        "Autovehicule articulate (tip TIR) şi autovehicule cu peste 4 axe",
        "Articulated trucks and vehicles with more than 4 axles",
    ),
    Category(
        "bus",
        "J",
        "Autobuze, autocare, microbuze cu peste 8+1 locuri",
        "Buses, coaches, minibuses with more than 8+1 seats",
    ),
    Category("tractor", "K", "Tractoare cu/fara remorci", "Tractors with or without trailers"),
    Category(
        "truck_with_trailer",
        "L",
        "Autocamioane şi derivate cu MTMA > 3,5t cu remorci",
        "Trucks > 3.5 t with trailers",
    ),
    Category(
        "light_vehicle_with_trailer",
        "M",
        "Autoturisme, autovehicule cu MTMA ≤ 3,5t cu remorcă",
        "Cars and vehicles ≤ 3.5 t with a trailer",
    ),
    Category(
        "animal_drawn",
        "N",
        "Vehicule cu tractiune animala",
        "Horse-drawn (animal-drawn) vehicles",
    ),
)

# Our proposal for tests, not approved by the engineer yet. Only groups that cover more
# than one column are listed: C, D, J and the rare categories use their category id.
GROUPS = (
    Group("light_vehicle", ("E", "F"), "Vans and light trucks"),
    Group("truck", ("G", "H", "I", "L"), "Trucks, all axle counts"),
)

# Columns K, M and N. Rows with these always need a manual review.
RARE_CATEGORIES = frozenset({"tractor", "light_vehicle_with_trailer", "animal_drawn"})

_COLUMNS = {c.id: (c.column,) for c in CATEGORIES} | {g.id: g.columns for g in GROUPS}


def columns_for(category_id: str) -> tuple[str, ...]:
    """Template columns covered by a category or group id.

    For a group this says which columns it covers, not how to split a count between them.
    That rule is still open with the engineer.
    """
    return _COLUMNS[category_id]


def _check_category_id(value: str) -> str:
    if value not in _COLUMNS:
        raise ValueError(f"unknown category {value!r}, expected one of: {', '.join(_COLUMNS)}")
    return value


CategoryId = Annotated[str, AfterValidator(_check_category_id)]
