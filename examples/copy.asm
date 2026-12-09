# Initialize three signed words at byte addresses 1000, 1002, 1004.
R0 = 1000
R1 = -7
M[R0 + 0] = R1
R1 = 0
M[R0 + 2] = R1
R1 = 25
M[R0 + 4] = R1
# Copy the array to 1100, 1102, 1104 without modifying the source.
R0 = 1100
R1 = M[1000]
M[R0 + 0] = R1
R1 = M[1002]
M[R0 + 2] = R1
R1 = M[1004]
M[R0 + 4] = R1
