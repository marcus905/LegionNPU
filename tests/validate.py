import hashlib
import time
from pathlib import Path

import numpy as np
import pyxrt as xrt

N = 256
BDF = "0000:07:00.1"

print("=== LegionNPU Numerical Validation ===")
print("Device:", BDF)
print("Operation: INT16 x INT16 -> INT32 GEMM")
print("Matrix dimensions:", N, N)

for name in ("gemm.xclbin", "gemm.insts"):
    digest = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    print(name, digest)

dev = xrt.device(BDF)
xb = xrt.xclbin("gemm.xclbin")
dev.register_xclbin(xb)

ctx = xrt.hw_context(dev, xb.get_uuid())
names = [k.get_name() for k in xb.get_kernels()]
print("Available kernels:", names)

if len(names) != 1:
    raise RuntimeError("Unexpected kernel layout")

kernel = xrt.kernel(ctx, names[0])

TO = xrt.xclBOSyncDirection.XCL_BO_SYNC_BO_TO_DEVICE
FROM = xrt.xclBOSyncDirection.XCL_BO_SYNC_BO_FROM_DEVICE

instructions = Path("gemm.insts").read_bytes()
assert len(instructions) > 0
assert len(instructions) % 4 == 0

bi = xrt.bo(
    dev, len(instructions),
    xrt.bo.flags.cacheable, kernel.group_id(1)
)

np.frombuffer(bi.map(), dtype=np.uint8)[:] = np.frombuffer(instructions, dtype=np.uint8)

bi.sync(TO, len(instructions), 0)

def allocate(size, arg):
    return xrt.bo(
        dev, size,
        xrt.bo.flags.host_only,
        kernel.group_id(arg)
    )

ba = allocate(N*N*2, 3)
bb = allocate(N*N*2, 4)
bc = allocate(N*N*4, 5)

av = np.frombuffer(ba.map(), dtype=np.int16)
bv = np.frombuffer(bb.map(), dtype=np.int16)
cv = np.frombuffer(bc.map(), dtype=np.int32)

rng = np.random.default_rng(7840)

cases = [
    (
        "Identity",
        rng.integers(-100, 101, (N,N), dtype=np.int16),
        np.eye(N, dtype=np.int16)
    ),
    (
        "Random signed",
        rng.integers(-100, 101, (N,N), dtype=np.int16),
        rng.integers(-100, 101, (N,N), dtype=np.int16)
    ),
    (
        "Constant",
        np.full((N,N), 3, dtype=np.int16),
        np.full((N,N), -7, dtype=np.int16)
    )
]

for name, a, b in cases:
    print("\nTEST:", name, flush=True)

    reference = a.astype(np.int32) @ b.astype(np.int32)

    av[:] = a.ravel()
    bv[:] = b.ravel()
    cv.fill(0x5A5A5A5A)

    ba.sync(TO, av.nbytes, 0)
    bb.sync(TO, bv.nbytes, 0)
    bc.sync(TO, cv.nbytes, 0)

    start = time.perf_counter()

    job = kernel(
        3, bi, len(instructions),
        ba, bb, bc, 0, 0
    )

    state = job.wait()

    elapsed = time.perf_counter() - start
    print("NPU completion state:", state)

    if state != xrt.ert_cmd_state.ERT_CMD_STATE_COMPLETED:
        raise RuntimeError("NPU command failed")

    bc.sync(FROM, cv.nbytes, 0)

    result = cv.copy().reshape(N,N)
    errors = np.count_nonzero(result != reference)

    difference = np.abs(
        result.astype(np.int64) -
        reference.astype(np.int64)
    )

    print("Matching elements:", N*N-errors, "/", N*N)
    print("Maximum absolute error:", difference.max())
    print("NPU result checksum:",
          hashlib.sha256(result.tobytes()).hexdigest())
    print("CPU reference checksum:",
          hashlib.sha256(reference.tobytes()).hexdigest())
    print("Dispatch + wait: %.3f ms" % (elapsed*1000))

    if errors:
        raise RuntimeError("NUMERICAL VALIDATION FAILED")

    print("RESULT: PASSED")

print("\nALL NUMERICAL TESTS PASSED")
print("Total verified elements:", len(cases)*N*N)
