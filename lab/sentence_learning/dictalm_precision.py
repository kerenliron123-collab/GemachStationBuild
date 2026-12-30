"""Hardware capability policy for DictaLM training and checkpoint loading."""
from __future__ import annotations


def supports_native_bf16(compute_capability: tuple[int, int]) -> bool:
    """Return whether the GPU architecture has native BF16 Tensor Core support."""
    if not isinstance(compute_capability, tuple) or len(compute_capability) != 2:
        raise ValueError("compute_capability must be a (major, minor) tuple")
    major, minor = compute_capability
    if isinstance(major, bool) or isinstance(minor, bool):
        raise ValueError("compute capability components must be integers")
    try:
        major, minor = int(major), int(minor)
    except (TypeError, ValueError) as exc:
        raise ValueError("compute capability components must be integers") from exc
    if major < 0 or minor < 0:
        raise ValueError("compute capability components cannot be negative")
    return major >= 8
