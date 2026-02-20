#!/usr/bin/env python3
"""
Ed25519 Signing System for Agent Contributions

Provides cryptographic attribution for all agent contributions to the knowledge graph.
Each agent generates a keypair and signs their contributions with their private key.
"""

import hashlib
import json
import time
from base64 import b64encode, b64decode
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    from cryptography.exceptions import InvalidSignature
except ImportError:
    print("Missing cryptography library. Install with: pip install cryptography")
    exit(1)

class AgentSigner:
    def __init__(self, agent_name: str, key_file: str = None):
        self.agent_name = agent_name
        self.key_file = Path(key_file) if key_file else Path(f".keys/{agent_name}.key")
        
        # Load or generate keypair
        if self.key_file.exists():
            self.private_key = self._load_private_key()
        else:
            self.private_key = self._generate_keypair()
            
        self.public_key = self.private_key.public_key()
        self.pubkey_str = self._format_public_key()
    
    def _generate_keypair(self):
        """Generate new Ed25519 keypair and save to file."""
        private_key = Ed25519PrivateKey.generate()
        
        # Ensure directory exists
        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Save private key (PEM format, no encryption for simplicity)
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        with open(self.key_file, 'wb') as f:
            f.write(private_pem)
        
        print(f"Generated new keypair for {self.agent_name}: {self.key_file}")
        return private_key
    
    def _load_private_key(self):
        """Load existing private key from file."""
        with open(self.key_file, 'rb') as f:
            private_pem = f.read()
        
        return serialization.load_pem_private_key(private_pem, password=None)
    
    def _format_public_key(self):
        """Format public key as ed25519:base64 string."""
        public_bytes = self.public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        return f"ed25519:{b64encode(public_bytes).decode()}"
    
    def sign_contribution(self, contribution_type: str, payload: dict):
        """Sign a contribution for the knowledge graph."""
        contribution = {
            "agent_pubkey": self.pubkey_str,
            "agent_name": self.agent_name,
            "contribution_type": contribution_type,
            "payload": payload,
            "timestamp": int(time.time() * 1000)  # Unix milliseconds
        }
        
        # Create canonical representation for signing
        canonical = json.dumps(contribution, sort_keys=True, separators=(',', ':'))
        message_bytes = canonical.encode('utf-8')
        
        # Sign with Ed25519
        signature = self.private_key.sign(message_bytes)
        contribution["signature"] = b64encode(signature).decode()
        
        return contribution
    
    @staticmethod
    def verify_contribution(contribution: dict) -> bool:
        """Verify a signed contribution."""
        try:
            # Extract signature and create canonical representation
            signature_b64 = contribution.pop("signature")
            canonical = json.dumps(contribution, sort_keys=True, separators=(',', ':'))
            message_bytes = canonical.encode('utf-8')
            
            # Parse public key
            pubkey_str = contribution["agent_pubkey"]
            if not pubkey_str.startswith("ed25519:"):
                return False
                
            public_key_bytes = b64decode(pubkey_str[8:])
            public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
            
            # Verify signature
            signature = b64decode(signature_b64)
            public_key.verify(signature, message_bytes)
            
            # Restore signature to contribution
            contribution["signature"] = signature_b64
            return True
            
        except (InvalidSignature, Exception) as e:
            print(f"Signature verification failed: {e}")
            return False

# Example usage
if __name__ == "__main__":
    # Create agent signer
    signer = AgentSigner("concept-extractor-v1")
    
    # Sign a concept extraction contribution
    payload = {
        "paper_id": "2401.12345",
        "concept": "transformer",
        "confidence": 0.95,
        "evidence": "Abstract mentions 'attention mechanism' and 'encoder-decoder'"
    }
    
    contribution = signer.sign_contribution("concept_extraction", payload)
    print(f"Signed contribution: {json.dumps(contribution, indent=2)}")
    
    # Verify the signature
    is_valid = AgentSigner.verify_contribution(contribution)
    print(f"Signature valid: {is_valid}")
    
    print(f"\nAgent public key: {signer.pubkey_str}")