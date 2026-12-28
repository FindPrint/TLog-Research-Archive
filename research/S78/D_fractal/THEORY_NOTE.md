# S78-D: exact ideal geometry and ensemble response

Each ideal coordinate is (X=\sum_{j\ge0}(1-r)r^j B_j), with independent fair binary digits and (0<r<1/2). There are (K) independent coordinates. At depth (J), each of (2^{KJ}) rectangular cylinders has mass (2^{-KJ}), diameter comparable to (r^J), and a nonzero sibling gap. These give the exact product Hausdorff, box, information and correlation dimension (D=K\ln 2/(-\ln r)) for the ideal law. Actual computed coordinates use 18 terms with finite precision and normalization by the sum of those weights; this finite support does not itself have nonzero asymptotic Hausdorff dimension. The computed estimates are finite-resolution proxies. The controls deliberately do not infer stochastic dynamics from dimensions alone.

For a refresh kernel, let each digit (i,j) retain its value with probability (a_{ij}), and otherwise be replaced by an independent fair bit. Refresh masks may share a common Bernoulli draw across a coordinate, a layer, the full array, or may be independent. Conditional on any particular mask, an initially independent fair product remains independent and fair after refresh, hence this is a stationary measure for all studied kernels. The expectation of one digit evolves as
$$
 E[B_{ij,t}]-1/2=a_{ij}^t(E[B_{ij,0}]-1/2).
$$
For independent all-one and all-zero initializations with normalized weights (w_j), the expected difference of the noiseless scalar average at slot (h) is
$$
 R(h)=\frac1K\sum_{i=1}^K\sum_{j=1}^{18}w_j a_{ij}^h.
$$
Independent measurement disturbances have zero mean. Identical geometric dimensions and stationary distributions can coexist with different (R(h)), even when the finite direct cloud is copied identically for a metrological comparison. This statement requires no learned detector, and does not classify deterministic chaos or a critical physical regime.

Scalar aggregation is a single linear row on the coordinate means. Its instantaneous rank is one, not (K). This is a statement about the observation operator, not a declaration that no dynamical system identification is possible from the time series. Some rates may leave distinct temporal signatures, but they are not identified merely by the rank or a scalar geometric dimension. The named statistical null C7 is tested separately from the admissibility and identification scope of C8.

At complete common support and fixed (n), multiplication by (ln n>0) cannot change the sign of (d-r_0). Furthermore
$$
 (d-r_0)\ln n=(d-4)\ln n+(4-r_0)\ln n.
$$
When (ln n) is already a model input, complete-support *unregularized* linear spans are identical for reference 2, 4 or 8 if the sole added column is this contrast. In a fitted prediction study, regularization, feature scaling/clipping, availability patterns and interactions can yield differences even when the complete-data information is algebraically redundant. Such differences are not unique identification of a physical threshold. Likewise (K) is the declared coordinate count, not the number of independent observations or necessarily a physical linear size. No redefinition of TLog is made.
