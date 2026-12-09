# Initial vector: -5, 3, 0, -2, 8, 0, 1, -9, 4, -1
# Expected vector: -1, 1, 0, -1, 1, 0, 1, -1, 1, -1
# Signed 16-bit words: byte addresses 1000, 1002, ..., 1018.
R0 = 1000
# Initialize all ten elements.
R1 = -5
M[R0 + 0] = R1
R1 = 3
M[R0 + 2] = R1
R1 = 0
M[R0 + 4] = R1
R1 = -2
M[R0 + 6] = R1
R1 = 8
M[R0 + 8] = R1
R1 = 0
M[R0 + 10] = R1
R1 = 1
M[R0 + 12] = R1
R1 = -9
M[R0 + 14] = R1
R1 = 4
M[R0 + 16] = R1
R1 = -1
M[R0 + 18] = R1
# Compute each sign and replace the original element.
R2 = sgn(M[1000])
M[R0 + 0] = R2
R2 = sgn(M[1002])
M[R0 + 2] = R2
R2 = sgn(M[1004])
M[R0 + 4] = R2
R2 = sgn(M[1006])
M[R0 + 6] = R2
R2 = sgn(M[1008])
M[R0 + 8] = R2
R2 = sgn(M[1010])
M[R0 + 10] = R2
R2 = sgn(M[1012])
M[R0 + 12] = R2
R2 = sgn(M[1014])
M[R0 + 14] = R2
R2 = sgn(M[1016])
M[R0 + 16] = R2
R2 = sgn(M[1018])
M[R0 + 18] = R2
