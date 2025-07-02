from solcx import compile_source, install_solc
from web3 import Web3
import json

install_solc('0.8.0')

# Setup Web3
web3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))  # or use Infura for testnet
web3.eth.default_account = web3.eth.accounts[0]

# Load contract
with open("contracts/Voting.sol", "r") as file:
    source_code = file.read()

# Compile
compiled_sol = compile_source(source_code, solc_version="0.8.0")
contract_id, contract_interface = compiled_sol.popitem()

abi = contract_interface['abi']
bytecode = contract_interface['bin']

Voting = web3.eth.contract(abi=abi, bytecode=bytecode)

# Create election candidates
candidates = ["Alice", "Bob"]
tx_hash = Voting.constructor(candidates).transact()
tx_receipt = web3.eth.wait_for_transaction_receipt(tx_hash)

contract_address = tx_receipt.contractAddress
print("Deployed at:", contract_address)

# Save ABI
with open("VotingABI.json", "w") as f:
    json.dump(abi, f)
