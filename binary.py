arr = [10, 32, 4, 2, 46, 2, 52]
arr.sort()  
target = 46

low = 0
high = len(arr) - 1

while low <= high:
    mid = (low + high) // 2
    if arr[mid] == target:
        print("Found at index:", mid)
        break 
    elif arr[mid] < target:
        low = mid + 1 
    else:
        high = mid - 1  
