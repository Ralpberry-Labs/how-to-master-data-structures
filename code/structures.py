"""Small, readable reference implementations of core data structures.

Standard library only. Each class is written for learning: clear names,
docstrings with time complexity, no clever tricks. In real projects prefer
the built-ins (list, dict, set, collections.deque, heapq).
"""

from __future__ import annotations

import heapq
from collections import OrderedDict


class DynamicArray:
    """Growable array. append is amortized O(1); get/set O(1)."""

    def __init__(self) -> None:
        self._capacity = 1
        self._size = 0
        self._data = [None] * self._capacity

    def __len__(self) -> int:
        return self._size

    def _check(self, i: int) -> None:
        if not 0 <= i < self._size:
            raise IndexError("index out of range")

    def __getitem__(self, i: int):
        self._check(i)
        return self._data[i]

    def __setitem__(self, i: int, value) -> None:
        self._check(i)
        self._data[i] = value

    def append(self, value) -> None:
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = value
        self._size += 1

    def pop(self):
        if self._size == 0:
            raise IndexError("pop from empty array")
        self._size -= 1
        value = self._data[self._size]
        self._data[self._size] = None
        if 0 < self._size <= self._capacity // 4:
            self._resize(self._capacity // 2)
        return value

    def _resize(self, capacity: int) -> None:
        new = [None] * capacity
        new[: self._size] = self._data[: self._size]
        self._data, self._capacity = new, capacity


class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, nxt=None):
        self.value = value
        self.next = nxt


class LinkedList:
    """Singly linked list with head and tail pointers."""

    def __init__(self, items=()):
        self.head = self.tail = None
        self._size = 0
        for x in items:
            self.append(x)

    def __len__(self) -> int:
        return self._size

    def __iter__(self):
        node = self.head
        while node:
            yield node.value
            node = node.next

    def prepend(self, value) -> None:  # O(1)
        self.head = _Node(value, self.head)
        if self.tail is None:
            self.tail = self.head
        self._size += 1

    def append(self, value) -> None:  # O(1)
        node = _Node(value)
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self._size += 1

    def remove(self, value) -> bool:  # O(n)
        prev, node = None, self.head
        while node:
            if node.value == value:
                if prev:
                    prev.next = node.next
                else:
                    self.head = node.next
                if node is self.tail:
                    self.tail = prev
                self._size -= 1
                return True
            prev, node = node, node.next
        return False

    def reverse(self) -> None:  # O(n), O(1) extra space
        prev, node = None, self.head
        self.tail = self.head
        while node:
            node.next, prev, node = prev, node, node.next
        self.head = prev


class Stack:
    """LIFO stack on a Python list. push/pop/peek O(1)."""

    def __init__(self):
        self._items = []

    def push(self, x) -> None:
        self._items.append(x)

    def pop(self):
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        return self._items[-1] if self._items else None

    def __len__(self) -> int:
        return len(self._items)


class Queue:
    """FIFO queue built from two stacks. Amortized O(1) per operation."""

    def __init__(self):
        self._in, self._out = [], []

    def enqueue(self, x) -> None:
        self._in.append(x)

    def dequeue(self):
        if not self._out:
            while self._in:
                self._out.append(self._in.pop())
        if not self._out:
            raise IndexError("dequeue from empty queue")
        return self._out.pop()

    def __len__(self) -> int:
        return len(self._in) + len(self._out)


class HashMap:
    """Separate-chaining hash map. Average O(1) get/put/delete."""

    def __init__(self, capacity: int = 8):
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def _bucket(self, key):
        return self._buckets[hash(key) % len(self._buckets)]

    def put(self, key, value) -> None:
        bucket = self._bucket(key)
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])
        self._size += 1
        if self._size > 0.75 * len(self._buckets):
            self._rehash()

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def delete(self, key) -> bool:
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def _rehash(self) -> None:
        old = self._buckets
        self._buckets = [[] for _ in range(len(old) * 2)]
        for bucket in old:
            for k, v in bucket:
                self._bucket(k).append([k, v])


class MinHeap:
    """Binary min-heap stored in a list. push/pop O(log n), peek O(1)."""

    def __init__(self, items=()):
        self._a = list(items)
        for i in reversed(range(len(self._a) // 2)):  # heapify O(n)
            self._down(i)

    def __len__(self) -> int:
        return len(self._a)

    def peek(self):
        return self._a[0] if self._a else None

    def push(self, x) -> None:
        self._a.append(x)
        i = len(self._a) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self._a[i] >= self._a[parent]:
                break
            self._a[i], self._a[parent] = self._a[parent], self._a[i]
            i = parent

    def pop(self):
        if not self._a:
            raise IndexError("pop from empty heap")
        top = self._a[0]
        last = self._a.pop()
        if self._a:
            self._a[0] = last
            self._down(0)
        return top

    def _down(self, i: int) -> None:
        n = len(self._a)
        while True:
            small, left, right = i, 2 * i + 1, 2 * i + 2
            if left < n and self._a[left] < self._a[small]:
                small = left
            if right < n and self._a[right] < self._a[small]:
                small = right
            if small == i:
                return
            self._a[i], self._a[small] = self._a[small], self._a[i]
            i = small


class BST:
    """Unbalanced binary search tree. O(h) operations, h = height."""

    class _N:
        __slots__ = ("key", "left", "right")

        def __init__(self, key):
            self.key, self.left, self.right = key, None, None

    def __init__(self, keys=()):
        self.root = None
        for k in keys:
            self.insert(k)

    def insert(self, key) -> None:
        if self.root is None:
            self.root = self._N(key)
            return
        node = self.root
        while True:
            if key == node.key:
                return
            side = "left" if key < node.key else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, self._N(key))
                return
            node = child

    def __contains__(self, key) -> bool:
        node = self.root
        while node:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def delete(self, key) -> None:
        self.root = self._delete(self.root, key)

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right
            while succ.left:
                succ = succ.left
            node.key = succ.key
            node.right = self._delete(node.right, succ.key)
        return node

    def inorder(self):
        out, stack, node = [], [], self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.key)
            node = node.right
        return out

    def height(self) -> int:
        def h(n):
            return 0 if n is None else 1 + max(h(n.left), h(n.right))

        return h(self.root)


class Trie:
    """Prefix tree. insert/search O(L), L = word length."""

    def __init__(self):
        self._root = {}

    def insert(self, word: str) -> None:
        node = self._root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def _walk(self, s: str):
        node = self._root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return bool(node and node.get("$"))

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None


class UnionFind:
    """Disjoint set union with path compression and union by size.

    Near-constant amortized time per operation (inverse Ackermann).
    """

    def __init__(self, n: int):
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True


class FenwickTree:
    """Binary indexed tree for prefix sums. update/query O(log n)."""

    def __init__(self, n: int):
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i: int, delta) -> None:  # 0-based index
        i += 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i

    def prefix_sum(self, i: int):  # sum of [0, i]
        i += 1
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & -i
        return total

    def range_sum(self, lo: int, hi: int):  # inclusive
        return self.prefix_sum(hi) - (self.prefix_sum(lo - 1) if lo > 0 else 0)


class LRUCache:
    """Least-recently-used cache. get/put O(1) via OrderedDict."""

    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._d = OrderedDict()

    def get(self, key, default=None):
        if key not in self._d:
            return default
        self._d.move_to_end(key)
        return self._d[key]

    def put(self, key, value) -> None:
        self._d[key] = value
        self._d.move_to_end(key)
        if len(self._d) > self.capacity:
            self._d.popitem(last=False)


# ---- graph algorithms on adjacency lists ----------------------------------

def bfs_shortest_path(graph: dict, start, goal):
    """Fewest-edges path in an unweighted graph, or None. O(V + E)."""
    from collections import deque

    prev = {start: None}
    q = deque([start])
    while q:
        node = q.popleft()
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = prev[node]
            return path[::-1]
        for nxt in graph.get(node, ()):
            if nxt not in prev:
                prev[nxt] = node
                q.append(nxt)
    return None


def dijkstra(graph: dict, source) -> dict:
    """Shortest distances from source; graph[u] = [(v, weight), ...].

    Non-negative weights only. O((V + E) log V) with a binary heap.
    """
    dist = {source: 0}
    pq = [(0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, float("inf")):
            continue  # stale entry
        for v, w in graph.get(u, ()):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def topological_sort(graph: dict) -> list:
    """Kahn's algorithm. Raises ValueError on a cycle. O(V + E)."""
    from collections import deque

    nodes = set(graph)
    for vs in graph.values():
        nodes.update(vs)
    indeg = {n: 0 for n in nodes}
    for vs in graph.values():
        for v in vs:
            indeg[v] += 1
    q = deque(sorted(n for n in nodes if indeg[n] == 0))
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in graph.get(u, ()):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) != len(nodes):
        raise ValueError("graph has a cycle")
    return order


def binary_search(a: list, target) -> int:
    """Index of target in sorted list a, or -1. O(log n)."""
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
