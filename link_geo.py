import math

def calc_link(x1,y1,x2,y2):
	dx = x2 -x1
	dy = y2 -y1
	length = math.hypot(dx,dy)
	angle_deg = math.degrees(math.atan2(dy,dx))
	return length, angle_deg

if __name__ == "__main__":
	x1, y1 = 0, 0
	x2, y2 = 3, 4
	L, ang = calc_link(x1, y1, x2, y2)
	print(f"杆长：{L:.3f}，姿态角：{ang:.2f}")
