# Numerical validation

The tested workload used community-compiled Phoenix XDNA1 GEMM binaries from https://huggingface.co/mrtib/phoenix-npu1-iron-kernels at revision 0c690ef2d85d91422be603aea6432ee8abbaf7de. These are not redistributed or independently audited. The IOMMU group was identity, so executing third-party accelerator instructions carries additional risk. Do not use untrusted workloads.

The tested files were gemm-256-1col.xclbin and gemm-256-1col.insts.txt, saved as gemm.xclbin and gemm.insts. Their recorded SHA-256 hashes were:

    29fa6a26b1cfb298411d5ac2fc7b716d089b9a4d8599cc0031a4aa7de9ab7102  gemm.xclbin
    ba4dc76dbeb00567508716be53044111591791f63394d3fb50f38d157a8492d8  gemm.insts

The Python harness used pyxrt and NumPy, direct device BDF 0000:07:00.1, kernel MLIR_AIE, deterministic RNG seed 7840, three patterns (identity, signed random, constant 3 times -7). It compared every output element with a CPU INT32 matrix product. See evidence/numerical-validation.txt for results. The exact harness is in tests/validate.py. Install python3-xrt and python3-numpy from Ubuntu. Use only a disposable live session, with no sensitive data accessible. The harness must be run in the directory containing the two verified workload files.
