from flask import Flask, jsonify, request
import base64

app = Flask(__name__)

# Mock envelope store
envelopes = {}

# ── Root health check ──────────────────────────────────────────────────
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "✅ Mock DocuSign Server is Running",
        "demo": True,
        "endpoints": [
            "GET  /docusign",
            "GET  /docusign/accounts/<account_id>/envelopes/<envelope_id>",
            "GET  /docusign/accounts/<account_id>/envelopes/<envelope_id>/documents/combined",
            "POST /docusign/accounts/<account_id>/envelopes",
            "POST /docusign/accounts/<account_id>/envelopes/<envelope_id>/views/recipient",
            "GET  /docusign/sign?envelopeId=xxx"
        ]
    })

# ── Base URL check ─────────────────────────────────────────────────────
@app.route("/docusign", methods=["GET"])
def docusign_home():
    return jsonify({
        "status": "✅ Mock DocuSign Base URL Active",
        "message": "Use full API paths below this base URL"
    })

# ── Step 5: Get envelope status ────────────────────────────────────────
@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>", methods=["GET"])
def get_envelope(account_id, envelope_id):
    return jsonify({
        "envelopeId": envelope_id,
        "status": "completed",
        "signerEmail": "procurement@acmecorp.com",
        "completedDateTime": "2026-04-01T12:00:00Z"
    })

# ── Step 6 & 8: Download signed/final document ─────────────────────────
@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>/documents/combined", methods=["GET"])
def get_document(account_id, envelope_id):
    dummy_pdf = base64.b64encode(b"%PDF-1.4 mock signed contract content").decode()
    return jsonify({
        "documentBase64": dummy_pdf,
        "fileName": f"SignedContract_{envelope_id}.pdf"
    })

# ── Step 7a: Create counter-sign envelope ─────────────────────────────
@app.route("/docusign/accounts/<account_id>/envelopes", methods=["POST"])
def create_envelope(account_id):
    body = request.json
    new_id = "MOCK-ENV-" + str(len(envelopes) + 1).zfill(4)
    envelopes[new_id] = {"status": "sent", "body": body}
    return jsonify({
        "envelopeId": new_id,
        "status": "sent",
        "uri": f"/docusign/accounts/{account_id}/envelopes/{new_id}"
    }), 201

# ── Step 7b: Get embedded signing URL ─────────────────────────────────
@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>/views/recipient", methods=["POST"])
def get_signing_url(account_id, envelope_id):
    return jsonify({
        "url": f"http://localhost:5000/docusign/sign?envelopeId={envelope_id}&mock=true"
    })

# ── Mock signing page ──────────────────────────────────────────────────
@app.route("/docusign/sign", methods=["GET"])
def mock_sign_page():
    envelope_id = request.args.get("envelopeId", "UNKNOWN")
    return f"""
    <html>
    <body style="font-family:Arial; padding:40px;">
        <h2>✅ DEMO: Contract {envelope_id} Counter-Signed Successfully</h2>
        <p>This is a mock DocuSign signing page.</p>
        <p><b>Envelope ID:</b> {envelope_id}</p>
        <p><b>Signed by:</b> RevOps Team - Thiru Technologies</p>
        <p><b>Timestamp:</b> 2026-04-01T12:00:00Z</p>
    </body>
    </html>
    """

# ── MUST be last ───────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(port=5000, debug=True)