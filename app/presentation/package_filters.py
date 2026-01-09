from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query


@dataclass
class PackageFilter:
    filter_by_calc_delivery: bool | None = None
    filter_by_type: int | None = None


def get_filter_params(
    filter_by_calc_delivery: Annotated[bool | None, Query()] = None,
    filter_by_type: Annotated[int | None, Query(ge=1, le=3)] = None,
):
    return PackageFilter(filter_by_calc_delivery, filter_by_type)


FilterDep = Annotated[PackageFilter, Depends(get_filter_params)]
