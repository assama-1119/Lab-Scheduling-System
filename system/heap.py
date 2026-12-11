# system/heap.py

class MaxHeap:
    def __init__(self):
        self.heap = []

    def is_empty(self):
        return len(self.heap) == 0

    def insert(self, app):
        """插入元素并上浮（Sift Up）"""
        self.heap.append(app)
        self._sift_up(len(self.heap) - 1)

    def extract_max(self):
        """取出堆顶元素（最高优先级）并下沉（Sift Down）"""
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()

        max_item = self.heap[0]
        self.heap[0] = self.heap.pop()  # 把最后一个元素放到堆顶
        self._sift_down(0)
        return max_item

    def _sift_up(self, index):
        parent_index = (index - 1) // 2
        # 如果当前节点优先级大于父节点，则交换
        if index > 0 and self.heap[index].priority_score > self.heap[parent_index].priority_score:
            self.heap[index], self.heap[parent_index] = self.heap[parent_index], self.heap[index]
            self._sift_up(parent_index)

    def _sift_down(self, index):
        largest = index
        left = 2 * index + 1
        right = 2 * index + 2

        if left < len(self.heap) and self.heap[left].priority_score > self.heap[largest].priority_score:
            largest = left
        if right < len(self.heap) and self.heap[right].priority_score > self.heap[largest].priority_score:
            largest = right

        if largest != index:
            self.heap[index], self.heap[largest] = self.heap[largest], self.heap[index]
            self._sift_down(largest)