"""Simulasi inventaris komponen darah mudah rusak (FEFO, umur simpan 35 hari)."""
from collections import deque


class BloodInventory:
    def __init__(self, shelf_life=35, initial_age=10, initial_qty=0):
        self.shelf_life = shelf_life
        self.batches = deque()
        if initial_qty > 0:
            self.batches.append([initial_age, float(initial_qty)])

    def on_hand(self):
        return sum(q for _, q in self.batches)

    def receive(self, qty):
        if qty > 0:
            self.batches.append([0.0, float(qty)])

    def age_one_day(self):
        expired = 0.0
        for b in self.batches:
            b[0] += 1
        while self.batches and self.batches[0][0] > self.shelf_life:
            expired += self.batches.popleft()[1]
        return expired

    def issue(self, demand):
        remaining = float(demand)
        while remaining > 0 and self.batches:
            take = min(remaining, self.batches[0][1])
            self.batches[0][1] -= take
            remaining -= take
            if self.batches[0][1] <= 1e-9:
                self.batches.popleft()
        return float(demand) - remaining


if __name__ == "__main__":
    inv = BloodInventory(initial_qty=50)
    inv.receive(30)
    print("stok awal:", inv.on_hand(), "| terlayani hari ini:", inv.issue(40), "| sisa:", inv.on_hand())
