from flask import Flask, request, jsonify, render_template
from web3 import Web3
import requests
import json

app = Flask(__name__)

# ---------------- CONNECT TO GANACHE ----------------
GANACHE_URL = "http://127.0.0.1:7545"
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if not w3.is_connected():
    print("❌ Ganache not connected")
    exit()
else:
    print("✅ Connected to Ganache")

# ---------------- LOAD ABI ----------------
with open("abi.json") as f:
    abi = json.load(f)

# 🔴 PASTE YOUR LATEST DEPLOYED CONTRACT ADDRESS HERE
contract_address = "0x0d7F1F4F0eDfCC3C59F65Ac1391E62dfDC4D67Ea"
contract_address = Web3.to_checksum_address(contract_address)

# Check if contract exists
code = w3.eth.get_code(contract_address)
if code == b'':
    print("❌ No contract found at this address")
    exit()
else:
    print("✅ Contract found at address")

contract = w3.eth.contract(address=contract_address, abi=abi)

account = w3.eth.accounts[0]

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- UPLOAD ----------------
@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    # Upload to IPFS
    try:
        response = requests.post(
            "http://127.0.0.1:5001/api/v0/add",
            files={"file": file}
        )
        cid = response.json()["Hash"]
    except Exception as e:
        return jsonify({"error": "IPFS upload failed", "details": str(e)}), 500

    # Store on blockchain
    try:
        tx_hash = contract.functions.uploadDocument(cid).transact({
            "from": account
        })

        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    except Exception as e:
        return jsonify({"error": "Blockchain transaction failed", "details": str(e)}), 500

    return jsonify({
        "message": "File uploaded successfully",
        "cid": cid,
        "transaction_hash": tx_hash.hex(),
        "block_number": receipt.blockNumber
    })


# ---------------- GET DOCUMENTS ----------------
@app.route("/documents", methods=["GET"])
def get_documents():

    total = contract.functions.docCount().call()
    docs = []

    for i in range(1, total + 1):
        doc = contract.functions.documents(i).call()
        docs.append({
            "id": doc[0],
            "cid": doc[1],
            "owner": doc[2],
            "timestamp": doc[3]
        })

    return jsonify(docs)


# ---------------- VERIFY ----------------
@app.route("/verify/<cid>", methods=["GET"])
def verify(cid):

    total = contract.functions.docCount().call()

    for i in range(1, total + 1):
        doc = contract.functions.documents(i).call()
        if doc[1] == cid:
            return jsonify({
                "verified": True,
                "document_id": doc[0],
                "owner": doc[2],
                "timestamp": doc[3]
            })

    return jsonify({
        "verified": False,
        "message": "Document not found on blockchain"
    })


# ---------------- RUN ----------------
if __name__ == "__main__":
    print("🔥 FINAL APP RUNNING")
    app.run(debug=True)
