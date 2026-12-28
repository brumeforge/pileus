"""A device that holds one passkey, honest or not."""

import json
import secrets
from hashlib import sha256
from typing import Any

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.hashes import SHA256
from fido2.cose import ES256
from fido2.utils import websafe_decode, websafe_encode
from fido2.webauthn import (
    AttestationObject,
    AttestedCredentialData,
    AuthenticatorData,
    CollectedClientData,
)

Flags = AuthenticatorData.FLAG


class Device:
    def __init__(self) -> None:
        self.origin = "https://auth.example.com"
        # Whether it asks for a fingerprint, a face or a code.
        self.checks_the_person = True
        self._key = ec.generate_private_key(ec.SECP256R1())
        self._id = secrets.token_bytes(32)
        self._user = ""

    def create(self, options: Any) -> str:
        options = options["publicKey"]
        self._user = options["user"]["id"]
        key = ES256.from_cryptography_key(self._key.public_key())  # type: ignore[no-untyped-call]
        made = AttestedCredentialData.create(bytes(16), self._id, key)
        signed = self._signed_data(options["rp"]["id"], Flags.AT, made)
        attestation = AttestationObject.create("none", signed, {})
        client_data = self._client_data("webauthn.create", options)
        return self._answer(clientDataJSON=client_data, attestationObject=attestation)

    def get(self, options: Any) -> str:
        options = options["publicKey"]
        signed = self._signed_data(options["rpId"])
        client_data = self._client_data("webauthn.get", options)
        signature = self._key.sign(signed + sha256(client_data).digest(), ec.ECDSA(SHA256()))
        return self._answer(
            clientDataJSON=client_data,
            authenticatorData=signed,
            signature=signature,
            userHandle=websafe_decode(self._user),
        )

    def _signed_data(self, host: str, flags: int = 0, made: bytes = b"") -> AuthenticatorData:
        flags |= Flags.UP | (Flags.UV if self.checks_the_person else 0)
        host_hash = sha256(host.encode()).digest()
        data: AuthenticatorData = AuthenticatorData.create(host_hash, flags, 0, made)
        return data

    def _client_data(self, kind: str, options: Any) -> CollectedClientData:
        return CollectedClientData.create(kind, options["challenge"], self.origin)

    def _answer(self, **response: bytes) -> str:
        id = websafe_encode(self._id)
        return json.dumps(
            {
                "id": id,
                "rawId": id,
                "type": "public-key",
                "clientExtensionResults": {"credProps": {"rk": True}},
                "response": {name: websafe_encode(value) for name, value in response.items()},
            }
        )
