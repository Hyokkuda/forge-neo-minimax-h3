"""Bound the temporary up projection for packed H3 tokens."""
def add_projection(out, low, up, scale, row, linear, budget=96 * 1024**2):
    width = up.shape[0]
    start = 0 if row is None else row
    # Count leading batch dimensions too. The H3 stream is normally 2D.
    tokens = low.shape[-2]
    if not tokens:
        return
    batch = low.numel() // (tokens * low.shape[-1])
    size = max(1, budget // max(1, batch * width * low.element_size()))
    for i in range(0, tokens, size):
        update = linear(low[..., i:i+size, :], up)
        update.mul_(scale)
        out[..., i:i+size, start:start+width].add_(update.to(out.dtype))
        del update


def feed_forward_inplace(h, mlp, rows=12288):
    """Reuse the disposable normalized token buffer. MLP has no cross-token operations."""
    for i in range(0, h.shape[0], rows):
        part = h[i:i+rows]
        part.copy_(mlp(part))
    return h
