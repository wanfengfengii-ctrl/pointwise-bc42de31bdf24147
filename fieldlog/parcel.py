import json
from dataclasses import dataclass
from .covers import Covers
from .curve import Curve
from .identity import point_number, version


@dataclass(frozen=True)
class Parcel:
    point: int
    key: tuple
    curve: Curve
    covers: Covers

    def wire(self):
        prefix, extras = self.covers.wire()
        fields = [self.point, *self.key, self.curve.pair(), prefix, extras]
        return json.dumps(fields, separators=(',', ':')).encode('ascii')

    @classmethod
    def read(cls, wire):
        point, site, serial, samples, prefix, extras = json.loads(wire)
        return cls(point_number(point), version((site, serial)), Curve(*samples),
                   Covers.read(prefix, extras))
