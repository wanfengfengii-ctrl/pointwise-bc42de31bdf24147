from .parcel import Parcel


class PointState:
    def __init__(self):
        self.live = {}

    def accept(self, parcel):
        for existing in self.live.values():
            if parcel.key == existing.key or parcel.key in existing.covers:
                return
        doomed = [key for key in self.live if key in parcel.covers]
        for key in doomed:
            del self.live[key]
        self.live[parcel.key] = parcel

    def ordered(self):
        return tuple(self.live[key] for key in sorted(self.live))

    def dump(self):
        return [parcel.wire().hex() for parcel in self.ordered()]

    @classmethod
    def load(cls, records):
        state = cls()
        for record in records:
            parcel = Parcel.read(bytes.fromhex(record))
            state.live[parcel.key] = parcel
        return state
