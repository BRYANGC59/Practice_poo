k = 8
l1 = [1,2,3,4,5,6]
rot = k % len(l1)
l2 = []
l3 = []

for i in range(rot):
    print(i)
    l3.append(l1[i])
print(l2)
for i in range(len(l1) - rot):
    l2.append(l1[rot + i])
l2 += l3

print(l2)