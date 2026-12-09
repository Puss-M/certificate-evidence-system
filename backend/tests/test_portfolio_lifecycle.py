"""Replay a synthetic issue → verify → revoke → verify journey, with no listener or chain."""
import asyncio
import hashlib

import httpx

from app.core.config import settings
from app.main import app
from app.models.certificate import Certificate
from app.models.student import Student
from app.services import certificate_service


def test_synthetic_certificate_lifecycle(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "chain_rpc_url", None)
    monkeypatch.setattr(certificate_service, "DEFAULT_OUTPUT_DIR", tmp_path)
    student = Student(student_no="DEMO-ONLY-001", student_name="SYNTHETIC DEMO")
    db_session.add(student)
    db_session.commit()

    async def replay():
        admin = {"Authorization": "Bearer demo-admin-token"}  # existing test-only identity
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://testserver") as api:
            def data(response):
                response.raise_for_status()
                body = response.json()
                assert body["code"] == 0, body
                return body["data"]

            batch = data(await api.post("/api/admin/batches", headers=admin, json={
                "batch_name": "SYNTHETIC DEMO", "project_name": "DEMO ONLY",
                "student_ids": [student.student_id],
            }))
            issue = data(await api.post(f"/api/admin/batches/{batch['batch_id']}/generate", headers=admin))
            assert (issue["generated_count"], issue["failed_count"]) == (1, 0)
            cert = db_session.query(Certificate).filter_by(batch_id=batch["batch_id"]).one()
            path = (certificate_service.PROJECT_ROOT / cert.pdf_path).resolve()
            assert path.is_relative_to(tmp_path)
            original = path.read_bytes()
            digest = hashlib.sha256(original).hexdigest()
            verify = f"/api/verification/{cert.certificate_no}"

            async def verify_file(content):
                return data(await api.post(verify + "/file", files={"file": ("sample.pdf", content, "application/pdf")}))

            by_number = data(await api.get(verify))
            assert by_number["result"] == "PASS" and by_number["receipt_exists"]
            by_file = await verify_file(original)
            assert by_file["result"] == "PASS" and by_file["stored_hash"] == digest
            assert (await verify_file(original + b"\nDEMO CHANGE"))["result"] == "HASH_MISMATCH"
            reason = "Synthetic demo completed"
            revoke = f"/api/admin/certificates/{cert.certificate_no}/revoke"
            data(await api.post(revoke, headers=admin, json={"reason": reason}))
            after = data(await api.get(verify))
            assert (after["result"], after["revocation_reason"]) == ("REVOKED", reason)
            assert (await verify_file(original))["result"] == "REVOKED"
            assert (await api.post(revoke, headers=admin, json={"reason": reason})).status_code == 409
            print("ISSUED → PASS (number + PDF) → HASH_MISMATCH (modified copy) → REVOKED (number + original PDF)")

    asyncio.run(replay())
