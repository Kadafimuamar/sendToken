from web3 import Web3
from eth_account import Account
from dotenv import load_dotenv
import os
import sys
import time

# Load environment variables
load_dotenv()

# ====== KONFIGURASI ======
RPC_URL = os.getenv("RPC_URL")
WALLET_ADDRESS = os.getenv("WALLET_ADDRESS")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
DESTINATION_ADDRESS = os.getenv("TO_ADDRESS")

CHECK_INTERVAL = 0.1  # detik antar pengecekan saldo

# Setup Web3
w3 = Web3(Web3.HTTPProvider(RPC_URL))
if not w3.is_connected():
    print("❌ Gagal terhubung ke RPC.")
    sys.exit(1)

WALLET = Web3.to_checksum_address(WALLET_ADDRESS)
DEST = Web3.to_checksum_address(DESTINATION_ADDRESS)
acct = Account.from_key(PRIVATE_KEY)

print("✅ Connected:", w3.is_connected())
print("👛 Wallet pengirim:", WALLET)
print(f"🔎 Menunggu saldo masuk... (cek tiap {CHECK_INTERVAL} detik)")

while True:
    balance = w3.eth.get_balance(WALLET)

    if balance > 0:
        print("💰 Saldo terdeteksi:", w3.from_wei(balance, "ether"), "SOMI")

        # Estimasi biaya transaksi
        gas_limit = 21000
        gas_price = w3.eth.gas_price
        fee = gas_limit * gas_price

        if balance <= fee:
            print("❌ Saldo tidak cukup untuk biaya gas.")
        else:
            send_value = balance - fee
            print("➡️ Akan dikirim:", w3.from_wei(send_value, "ether"), "SOMI")
            print("🛠 Gas price:", w3.from_wei(gas_price, "gwei"), "gwei")

            # Buat & kirim tx
            nonce = w3.eth.get_transaction_count(WALLET)
            tx = {
                "nonce": nonce,
                "to": DEST,
                "value": send_value,
                "gas": gas_limit,
                "gasPrice": gas_price,
                "chainId": w3.eth.chain_id,
            }

            signed = acct.sign_transaction(tx)
            tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
            print("✅ Tx hash:", tx_hash.hex())
            break  # keluar loop setelah kirim

    else:
        print("⏳ Belum ada saldo, tunggu...")
        time.sleep(CHECK_INTERVAL)
