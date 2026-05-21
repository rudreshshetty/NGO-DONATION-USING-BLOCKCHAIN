from web3 import Web3
from config import Config
import json

class BlockchainUtils:
    """Blockchain utilities for Ethereum interactions"""
    
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(Config.WEB3_PROVIDER))
        self.network = Config.ETHEREUM_NETWORK
    
    def is_connected(self):
        """Check if connected to Ethereum network"""
        return self.w3.is_connected()
    
    def get_balance(self, address):
        """Get wallet balance in Wei and convert to Ether"""
        balance_wei = self.w3.eth.get_balance(address)
        balance_eth = self.w3.from_wei(balance_wei, 'ether')
        return balance_eth
    
    def get_gas_price(self):
        """Get current gas price"""
        gas_price = self.w3.eth.gas_price
        return self.w3.from_wei(gas_price, 'gwei')
    
    def get_transaction_status(self, tx_hash):
        """Get transaction status"""
        try:
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            if receipt:
                return {
                    'status': 'confirmed' if receipt['status'] == 1 else 'failed',
                    'block': receipt['blockNumber'],
                    'gas_used': receipt['gasUsed']
                }
            return {'status': 'pending'}
        except Exception as e:
            return {'error': str(e)}
    
    def validate_address(self, address):
        """Validate Ethereum address format"""
        return self.w3.is_address(address)
    
    def get_network_info(self):
        """Get network information"""
        return {
            'network': self.network,
            'chain_id': self.w3.eth.chain_id,
            'latest_block': self.w3.eth.block_number
        }

# Initialize blockchain utilities
blockchain = BlockchainUtils()
