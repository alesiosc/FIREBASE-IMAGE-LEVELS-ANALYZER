import sys
with open(r"C:\Users\Cameron\AppData\Local\Temp\opencode\ver.txt", "w") as f:
    f.write(sys.version + "\n")
    f.write("executable: " + sys.executable + "\n")
    f.write("OK\n")
