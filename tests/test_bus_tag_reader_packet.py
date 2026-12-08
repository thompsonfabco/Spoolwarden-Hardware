"""Fault injection into the proposal contract; these tests do not validate hardware."""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_bus_tag_reader_packet as packet


class PacketContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = packet.read_inputs()

    def setUp(self):
        self.inputs = deepcopy(self.baseline)

    def reconcile_electrical_copies(self):
        """Make a faulty circuit self-consistent so the safety contract must catch it."""
        electrical, bom = self.inputs[:2]
        rows = {row["ref"]: row for row in bom}
        nets = defaultdict(list)
        for part in electrical["components"]:
            rows[part["ref"]]["pin_nets"] = ";".join(
                f"{pin}={net if net is not None else 'NC'}" for pin, net in part["pins"].items())
            for pin, net in part["pins"].items():
                if net is not None:
                    nets[net].append({"ref": part["ref"], "pin": pin})
        electrical["nets"] = dict(nets)

    def component(self, ref):
        return next(part for part in self.inputs[0]["components"] if part["ref"] == ref)

    def findings(self):
        return "\n".join(packet.check_documents(*self.inputs))

    def test_checked_in_packet_reconciles(self):
        self.assertEqual(self.findings(), "")

    def test_coherent_rail_merge_is_rejected(self):
        for part in self.inputs[0]["components"]:
            part["pins"] = {pin: "3V3_MCU" if net == "3V3_PERIPH" else net
                            for pin, net in part["pins"].items()}
        self.reconcile_electrical_copies()
        self.assertIn("U7.8 net", self.findings())
        self.assertIn("U3.1 net", self.findings())

    def test_coherent_rs485_driver_enable_is_rejected(self):
        self.component("U4")["pins"]["3"] = "3V3_MCU"
        self.reconcile_electrical_copies()
        self.assertIn("U4.3 net", self.findings())

    def test_missing_mounting_hole_is_rejected(self):
        self.inputs[2]["board"]["mounting_holes"].pop()
        self.assertIn("packet mounting-hole count", self.findings())
        self.assertIn("mounting-hole positions/drills", self.findings())

    def test_wrong_c3_pad_function_is_rejected(self):
        self.component("U1")["pin_names"]["7"] = "GPIO21"
        self.assertIn("U1 pad 7 function versus shared C3 symbol", self.findings())

    def test_wrong_shared_socket_position_is_rejected(self):
        pad = next(p for p in packet.children(self.inputs[3], "pad") if p[1] == "9")
        packet.child(pad, "at")[1] = "12.7"
        self.assertIn("shared socket pad 9 position", self.findings())

    def test_claimed_interlock_validation_is_rejected(self):
        self.inputs[2]["interlock_physically_validated"] = True
        self.assertIn("interlock_physically_validated: must be False", self.findings())

    def test_bom_wiring_drift_is_rejected(self):
        row = next(row for row in self.inputs[1] if row["ref"] == "J4")
        row["pin_nets"] = "1=GND;2=3V3_PERIPH;3=SDA_PERIPH;4=SCL_PERIPH"
        self.assertIn("bom.csv J4 pin-to-net map", self.findings())


if __name__ == "__main__":
    unittest.main()
