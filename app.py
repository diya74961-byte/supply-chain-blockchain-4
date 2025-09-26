import streamlit as st
import hashlib
import datetime
import pandas as pd
import uuid

# ---------------- Blockchain Setup ----------------
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), {"message": "Genesis Block"}, "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), data, latest_block.hash)
        self.chain.append(new_block)


# Initialize blockchain in session state
if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()
if "customer_name" not in st.session_state:
    st.session_state.customer_name = "Default Customer"

# ---------------- Streamlit UI ----------------
st.set_page_config(page_title="Blockchain Supply Chain Tracker", layout="wide")
st.title("🔗 Blockchain-based Supply Chain Tracker")
st.write("Track the journey of products across the supply chain with blockchain transparency.")

# Tabs
tab1, tab2, tab3 = st.tabs(["➕ Add Transaction", "📊 Product Journey", "🧾 Blockchain Ledger"])

# ---------------- Add Transaction ----------------
with tab1:
    st.subheader("Add a new transaction to blockchain")

    role = st.selectbox("Select Role", ["Farmer", "Wholesaler", "Distributor", "Retailer", "Customer"])
    amount = st.number_input("Enter Amount (₹)", min_value=0.0, step=1.0)
    product_id = st.text_input("Product ID", value=str(uuid.uuid4())[:8])  # new ID each time
    customer_name = st.text_input("Customer Name (auto)", value=st.session_state.customer_name, disabled=True)

    if st.button("Add Transaction"):
        tx_data = {
            "role": role,
            "amount": amount,
            "time": str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            "product_id": product_id,
            "customer_name": customer_name
        }
        st.session_state.blockchain.add_block(tx_data)
        st.success(f"Transaction by {role} added for Product {product_id}")

# ---------------- Product Journey ----------------
with tab2:
    st.subheader("View Product Journey")
    search_id = st.text_input("Enter Product ID to search")

    records = []
    for block in st.session_state.blockchain.chain:
        if isinstance(block.data, dict) and block.data.get("product_id") == search_id:
            records.append(block.data)

    if records:
        df = pd.DataFrame(records)
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("No records found for this Product ID.")

# ---------------- Blockchain Ledger ----------------
with tab3:
    st.subheader("Complete Blockchain Ledger")
    ledger_data = []
    for block in st.session_state.blockchain.chain:
        ledger_data.append({
            "Index": block.index,
            "Timestamp": block.timestamp,
            "Data": block.data,
            "Hash": block.hash,
            "Prev_Hash": block.previous_hash
        })
    df_ledger = pd.DataFrame(ledger_data)
    st.dataframe(df_ledger, use_container_width=True)
