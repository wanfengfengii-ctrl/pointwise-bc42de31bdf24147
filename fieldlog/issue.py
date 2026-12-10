from .covers import Covers
from .curve import Curve
from .identity import point_number
from .parcel import Parcel


def issue(site, serial, sheet, point, samples):
    if sheet.site != site:
        raise ValueError('read sheet belongs to another station')
    point = point_number(point)
    curve = Curve(*samples)
    covers = Covers()
    for entry in sheet.entries(point):
        covers = covers.add(entry.key).union(entry.covers)
    return Parcel(point, (site, serial), curve, covers)
