import streamlit as st
import hashlib
import json
from time import time

# =========================
# Blockchain Class
# =========================
class Blockchain:
    def __init__(self):
        self.chain = []
        self.transactions = []
        # Create genesis block
        self.create_block(proof=1, previous_hash='0')

    def create_block(self, proof, previous_hash):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.transactions,
            'proof': proof,
            'previous_hash': previous_hash
        }
        self.transactions = []
        self.chain.append(block)
        return block

    def get_previous_block(self):
        return self.chain[-1]

    def proof_of_work(self, previous_proof):
        new_proof = 1
        check_proof = False
        while not check_proof:
            hash_operation = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            if hash_operation[:4] == '0000':
                check_proof = True
            else:
                new_proof += 1
        return new_proof

    def hash(self, block):
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def add_transaction(self, sender, receiver, amount):
        self.transactions.append({
            'sender': sender,
            'receiver': receiver,
            'amount': amount
        })
        return self.get_previous_block()['index'] + 1

    def is_chain_valid(self, chain):
        previous_block = chain[0]
        block_index = 1
        while block_index < len(chain):
            block = chain[block_index]
            if block['previous_hash'] != self.hash(previous_block):
                return False
            previous_proof = previous_block['proof']
            proof = block['proof']
            hash_operation = hashlib.sha256(
                str(proof**2 - previous_proof**2).encode()
            ).hexdigest()
            if hash_operation[:4] != '0000':
                return False
            previous_block = block
            block_index += 1
        return True


# =========================
# Streamlit Frontend
# =========================
st.set_page_config(page_title="Python Blockchain", layout="wide")
st.title("🧱 Decentralized Blockchain Ledger")

# Initialize blockchain (persistent during Streamlit session)
if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()
blockchain = st.session_state.blockchain

menu = st.sidebar.selectbox("Menu", ["Add Transaction", "Mine Block", "View Blockchain", "Validate Chain"])

if menu == "Add Transaction":
    st.subheader("Add New Transaction")
    sender = st.text_input("Sender:")
    receiver = st.text_input("Receiver:")
    amount = st.number_input("Amount:", min_value=0.0, format="%.2f")

    if st.button("Submit Transaction"):
        if sender and receiver and amount > 0:
            index = blockchain.add_transaction(sender, receiver, amount)
            st.success(f"✅ Transaction added successfully and will be included in block {index}")
        else:
            st.warning("⚠️ Please fill all fields before submitting")

elif menu == "Mine Block":
    st.subheader("Mine a New Block ⛏️")
    previous_block = blockchain.get_previous_block()
    previous_proof = previous_block['proof']
    with st.spinner("Mining in progress... ⏳"):
        proof = blockchain.proof_of_work(previous_proof)
    previous_hash = blockchain.hash(previous_block)
    block = blockchain.create_block(proof, previous_hash)

    st.success("🎉 Block Mined Successfully!")
    st.write("### Block Details:")
    st.json(block)

elif menu == "View Blockchain":
    st.subheader("📜 Complete Blockchain Ledger")
    st.write(f"**Total Blocks:** {len(blockchain.chain)}")
    for block in blockchain.chain:
        st.write(f"### 🔹 Block {block['index']}")
        st.json(block)

elif menu == "Validate Chain":
    st.subheader("🔍 Validate Blockchain Integrity")
    valid = blockchain.is_chain_valid(blockchain.chain)
    if valid:
        st.success("✅ The Blockchain is valid and untampered.")
    else:
        st.error("❌ Blockchain validation failed! Data may have been altered.")
