"""Schema upcasters: pure functions that lift old payloads to the next schema version."""


class UpcastError(Exception):
    pass


class UpcasterRegistry:
    def __init__(self):
        self._fns = {}

    def register(self, type, from_sv):
        """Decorator: fn(data) -> data migrating `type` payloads from_sv -> from_sv+1."""
        def deco(fn):
            if (type, from_sv) in self._fns:
                raise UpcastError("duplicate upcaster for %s v%d" % (type, from_sv))
            self._fns[(type, from_sv)] = fn
            return fn
        return deco

    def latest(self, type):
        svs = [sv for (t, sv) in self._fns if t == type]
        return max(svs) + 1 if svs else 1

    def upcast(self, type, sv, data):
        latest = self.latest(type)
        if sv > latest:
            raise UpcastError("%s has schema v%d, newer than known v%d" % (type, sv, latest))
        while (type, sv) in self._fns:
            data = self._fns[(type, sv)](data)
            sv += 1
        return sv, data
