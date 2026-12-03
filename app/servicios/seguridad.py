"""Utilidades criptográficas para contraseñas usando solo la biblioteca estándar."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000
LONGITUD_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_bytes(LONGITUD_SAL)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        ITERACIONES,
    )
    return f"{ALGORITMO}${ITERACIONES}${sal.hex()}${derivado.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña en texto plano contra un hash PBKDF2-SHA256 guardado."""
    partes = hash_guardado.split("$")
    if len(partes) != 4:
        return False

    algoritmo, iter_texto, sal_hex, hash_hex = partes
    if algoritmo != ALGORITMO:
        return False

    try:
        iteraciones = int(iter_texto)
        sal = bytes.fromhex(sal_hex)
        esperado = bytes.fromhex(hash_hex)
    except ValueError:
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        iteraciones,
    )
    return hmac.compare_digest(actual, esperado)
