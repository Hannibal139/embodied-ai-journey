import numpy as np
import matplotlib.pyplot as plt
from kinematics import forward

plt.rcParams["figure.dpi"] = 180

def main():
	xs, ys = [], []
	sx, sy = [], []
	for q1 in range(0, 181, 2):
		for q2 in range(0,181,2):
			x, y, _ = forward(q1, q2)
			xs.append(x)
			ys.append(y)
			if q2 in (0,180):
				sx.append(x)
				sy.append(y)
	plt.scatter(xs, ys, s=1, c="#4488ff", alpha=0.6)
	plt.scatter(sx, sy, s=3, c="red")
	plt.axis("equal")
	plt.xlabel("x")
	plt.ylabel("y")
	plt.title("workspace, red: singularity")
	plt.savefig("figs/workspace.png", bbox_inches="tight")
	plt.close()

if __name__ == "__main__":
	main()
