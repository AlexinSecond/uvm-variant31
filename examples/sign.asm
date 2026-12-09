# Initialize three words, then replace each by its sign.
R0 = 1000
R1 = -7
M[R0 + 0] = R1
R1 = 0
M[R0 + 2] = R1
R1 = 25
M[R0 + 4] = R1
R2 = sgn(M[1000])
M[R0 + 0] = R2
R2 = sgn(M[1002])
M[R0 + 2] = R2
R2 = sgn(M[1004])
M[R0 + 4] = R2
