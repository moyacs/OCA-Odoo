# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import logging

from odoo.tests.common import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestAuditlogHttp(HttpCase):
    def test_read_only_cursor(self):
        self.authenticate("admin", "admin")
        rule = self.env["auditlog.rule"].create(
            {
                "name": "res.partner",
                "model_id": self.env.ref("base.model_res_partner").id,
                "log_read": True,
                "log_type": "full",
                "state": "subscribed",
            }
        )
        self.addCleanup(rule.unsubscribe)
        partner = self.env.ref("base.partner_demo")
        with self.assertNoLogs("odoo", level=logging.ERROR):
            self.make_jsonrpc_request(
                "/web/dataset/call_kw",
                params={
                    "model": "res.partner",
                    "method": "read",
                    "args": [partner.ids],
                    "kwargs": {},
                },
                headers={
                    "Cookie": f"session_id={self.session.sid};",
                },
            )
        logs = self.env["auditlog.log"].search(
            [
                ("model_id", "=", rule.model_id.id),
                ("method", "=", "read"),
                ("res_id", "=", partner.id),
            ]
        )
        self.assertEqual(len(logs), 1)
